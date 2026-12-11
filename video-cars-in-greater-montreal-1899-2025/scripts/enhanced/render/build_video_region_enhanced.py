#!/usr/bin/env python
"""Builder V2: the RENDERER of the enhanced English region video « Cars in Greater Montréal, 1899–2025 »
(region/PROTOCOL_region_video_enhanced.md: sections 0-11 proposed, 12-17 the owner's rulings, which override; the
FROZEN timeline of section 16: 4,699 frames, 156.633 s at 30 frames a second).
Builder V4 (December 11, 2026; protocol section 32): the title card before the fade-out has the ruled text (a title and
one paragraph with « total » in the italic face; the bold line removed) and lasts 10 s (15 + 270 + 15 frames); THE
FROZEN TIMELINE is now 5,419 frames, 180.633 s: frames 0-4128 unchanged, the card 4129-4428, and every part after it
moved by 180 frames intact. Outputs are v4 (v1, v2 and v3 are refused).

Run (interpreter python):
  build_video_region_enhanced.py                 STILLS (default): frame_plan.csv with its asserts, the stills listed in
                                                  STILL_FRAMES (1920 x 1080 PNG) and a contact sheet; no video
  build_video_region_enhanced.py --plan-only     frame_plan.csv and its asserts only
  build_video_region_enhanced.py --lowres        every frame at 960 x 540 + the MP4 (crf 18, 20 ... until < 30 MiB, preset medium)
  build_video_region_enhanced.py --master        every frame at 1920 x 1080 + the MP4 (crf 16, preset slow), silent
  options: --workers=N (default 8), --keep-frames, --frames=a-b (render only those frames, no encode; for tests)

The posted renderer region/video/build_video_region.py and every other existing script are IMPORTED READ ONLY. Module
attributes set at run time (each listed in the report): build_video_region.A15_COLOUR = #3a3a3a (the owner's dark grey);
build_video_region.CAPTION (the fade-out caption, frame by frame, restored after each frame); build_video_region._g
entries (the frame's state, as the posted functions read them; the status of the year shown is set for a fade-out frame
and restored after it); build_video_region.plt (a figure class whose savefig adds this video's overlays and checks
them before saving, as builders C and P did); build_video_region.FRAMES / MP4 / RAID_COPY (pointed at this builder's
own folders, so that no posted writer could touch the posted frames or video); underlay.BUILDINGS_BELOW_M = 1e9 (as the
posted _init). The posted module reads « --master » from sys.argv at import: it is imported with this script's own
arguments hidden, so its MASTER stays False and its own frame folders are never named.

Frames 0-1963 are the posted master's (or low-resolution pass's) frames, COPIED byte for byte from
cache/region/region_{master,lowres}_frames/ (SHA-256 of source and copy asserted equal); everything from frame 1964 is
drawn here by the posted draw_frame with this video's additions.

Builder VF (December 11, 2026; protocol sections 30 and 36): --lang=fr (default en) draws the FRENCH version on the same
frozen timeline. The texts come from strings_enhanced_fr.py (its POSTED dictionary for the texts the posted modules
draw); the posted modules' text attributes are set at run time (use_lang, listed there), every number is set in the
French format, and frames 0-1963 are RE-RENDERED in French by the posted code (no French region video was ever posted).
In French every file this script writes in the repository folder carries « _fr » (frame_plan_fr.csv,
render_log_<mode>_fr.txt, stills_check_fr.csv ...), the stills go to stills_fr_v1/, and the MP4 names are
region_enhanced_{lowres,master}_fr_v1.mp4 (English names refused in French, French names in English). The English
output is unchanged (its frame_plan.csv asserted identical before and after builder VF's edits).
Builder VF2 (December 11, 2026; protocol section 38): the French title card's title at 68 px bold (was 74), two lines within
the paragraph's 1,540 px; French stills now go to stills_fr_v2/ (stills_fr_v1/ is builder VF's, kept).
"""
import sys
sys.dont_write_bytecode = True
import hashlib
import json
import math
import re
import shutil
import subprocess
import time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent                 # region/enhanced/render
ENH = HERE.parent                                      # region/enhanced
REGION = ENH.parent                                    # region
VIDEO = REGION / "video"
for p_ in (str(VIDEO), str(ENH / "colour"), str(HERE)):
    if p_ not in sys.path:
        sys.path.insert(0, p_)

ARGS = sys.argv[1:]
MODE = "master" if "--master" in ARGS else "lowres" if "--lowres" in ARGS else "plan" if "--plan-only" in ARGS else "stills"
LANG = next((a_.split("=", 1)[1] for a_ in ARGS if a_.startswith("--lang=")), "en")       # builder VF: --lang=fr
assert LANG in ("en", "fr"), LANG
FR = LANG == "fr"
SFX = "_fr" if FR else ""                  # every file this script writes in the repository folder, in French
_saved_argv = sys.argv
sys.argv = [sys.argv[0]]           # the posted module must not see « --master »: its MASTER and frame folders stay as posted
import build_video_region as bv    # the posted video's frame code (read only)
import stills_colour as SC         # builder C's colour layer and class reader (read only; it swaps bv.plt, overridden below)
sys.argv = _saved_argv
import strings_enhanced_en as S_EN
if FR:
    import strings_enhanced_fr as S        # the French texts (protocol sections 30 and 36: ruled)
else:
    S = S_EN

import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import matplotlib
import matplotlib.pyplot as _plt
from matplotlib import patheffects
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.backends.backend_agg import get_hinting_flag
from matplotlib.patches import Ellipse, Rectangle
from scipy import ndimage

R2, R1, A, U = bv.R2, bv.R1, bv.A, bv.U
assert not bv.MASTER and bv.DOT_COLOUR.lower() == "#1b3a6b"

# ------------------------------------------------------------------ paths (posted caches are read, never written)
POSTED_CACHE = bv.CACHE                                                          # cache/region (posted frames: READ ONLY)
ENH_CACHE = POSTED_CACHE.parent / "region_enhanced"
RCACHE = ENH_CACHE / "render"                                                    # this builder's caches and frames
OUTDIR = Path("VLR_OUT/region_enhanced/render")   # placeholder VLR_OUT: the folder of outputs (stills, frames, videos)
STILLS = OUTDIR / ("stills_fr_v2" if FR else "stills_v8")   # builder V4 (section 32); builder VF: French stills_fr_v1; VF2 (section 38): stills_fr_v2
POSTED_FRAMES = {"master": POSTED_CACHE / "region_master_frames", "lowres": POSTED_CACHE / "region_lowres_frames"}
POSTED_MP4 = {"master": Path("VLR_OUT/region/region_A_master_v1.mp4"),
              "lowres": Path("VLR_OUT/region/region_A_lowres_v1.mp4")}   # placeholder VLR_OUT: the posted region video's two files
FRAMES_DIR = {"master": RCACHE / ("master_frames" + SFX), "lowres": RCACHE / ("lowres_frames" + SFX)}
MP4_NAMES = {"en": {"master": "region_enhanced_master_v4.mp4", "lowres": "region_enhanced_lowres_v4.mp4"},   # builder V4 (section 32): v4 (v1, v2 and v3 kept untouched)
             "fr": {"master": "region_enhanced_master_fr_v1.mp4", "lowres": "region_enhanced_lowres_fr_v1.mp4"}}  # builder VF
MP4_OUT = {k: OUTDIR / v for k, v in MP4_NAMES[LANG].items()}
MASTER_STILLS_DIR = OUTDIR / ("master_fr_v1_stills" if FR else "master_v4_stills")
CHECKSUMS_NAME = "checksums_master_fr_v1.txt" if FR else "checksums_master_v4.txt"
assert not any(v.name.endswith(("_v1.mp4", "_v2.mp4", "_v3.mp4")) for v in MP4_OUT.values() if not FR)
assert all(("_fr_" in v.name) == FR for v in MP4_OUT.values()) and (FR or not any(v.name in MP4_NAMES["fr"].values() for v in MP4_OUT.values())) \
    and (not FR or not any(v.name in MP4_NAMES["en"].values() or v.name.startswith(("region_enhanced_master_v", "region_enhanced_lowres_v"))
                           for v in MP4_OUT.values())), "an English MP4 name in French or a French one in English"
assert ("_fr" in MASTER_STILLS_DIR.name) == FR and ("_fr_" in CHECKSUMS_NAME) == FR and ("_fr" in STILLS.name) == FR
bv.FRAMES = RCACHE / "guard_posted_FRAMES_never_written"                           # run-time guard (see the docstring)
bv.MP4 = OUTDIR / "guard_posted_MP4_never_written.mp4"
bv.RAID_COPY = OUTDIR / "guard_posted_RAID_COPY_never_written.mp4"
PATHDIR = ENH / "path"
LIFE = ENH / "lifespan"
CLASSES = ENH_CACHE / "classes"

# ------------------------------------------------------------------ the frozen timeline (protocol section 16)
W, H, DPI = bv.W, bv.H, bv.DPI
MAP_TOP, MAP_BOTTOM = R2.MAP_TOP, R2.MAP_BOTTOM
FPS, TOTAL = 30, 5419                      # protocol section 32: the title card of 10 s, 5,419 frames (180.633 s)
PARTS = [("reused", 0, 1963), ("onset hold", 1964, 2023), ("years 2012-2025", 2024, 2233), ("hold end of 2025", 2234, 2293),
         ("fuel segment: clear", 2294, 2323), ("fuel segment: battery-electric added", 2324, 2413),
         ("fuel segment: battery-electric hold", 2414, 2443), ("fuel segment: hybrid added", 2444, 2533),
         ("fuel segment: hybrid hold", 2534, 2563), ("fuel segment: other added", 2564, 2683), ("fuel segment: other hold", 2684, 2713),
         ("zoom in", 2714, 2893), ("hold before the pan", 2894, 2953), ("pan", 2954, 3918), ("hold after the pan", 3919, 3948),
         ("zoom out", 3949, 4128), ("title card", 4129, 4428), ("fade-out opening hold", 4429, 4488), ("fade-out 2026-2066", 4489, 5103),
         ("last hold", 5104, 5298), ("closing card", 5299, 5418)]
FROZEN = (1964, 60, 210, 60, 30, 90, 30, 90, 30, 120, 30, 180, 60, 965, 30, 180, 300, 60, 615, 195, 120)   # section 32
CARD2_0, CARD2_IN, CARD2_OUT, CARD2_N = 4129, 15, 15, 300   # the title card (section 32): 15 frames in from the map, 270 held, 15 out to the map
CARD2_HOLD = CARD2_N - CARD2_IN - CARD2_OUT    # 270 frames (9 s) held
CARD2_SHIFT = 180                              # section 32: the card is 180 frames longer than section 25's; every later part moves by 180
SEG0, SHIFT = 2294, 420                        # the fuel segment (frames 2294-2713) moves everything after it by 420 frames
FADEHOLD0, CLOSE0 = 4429, 5299                 # section 25's 4249 and 5119, + 180
TAIL0 = 2714                                   # plan frame 0 of camera_plan.csv (section 24)
FADE0 = 4489                                   # fade-out frame 0 (2026: t in (2026, 2026 + 1/15]); 15 frames a year (section 20); 4309 + 180
FADE_FPY, FADE_N = 15, 615                     # fade-out frames a year, fade-out frames (2026-2066)
LAST_HOLD0 = 5104                              # 4924 + 180
assert (CARD2_0 + CARD2_N == FADEHOLD0 == 4249 + CARD2_SHIFT and FADE0 == FADEHOLD0 + 60 == 4309 + CARD2_SHIFT
        and LAST_HOLD0 == FADE0 + FADE_N == 4924 + CARD2_SHIFT and CLOSE0 == LAST_HOLD0 + 195 == 5119 + CARD2_SHIFT
        and TOTAL == CLOSE0 + 120 == 5239 + CARD2_SHIFT and CARD2_HOLD == 270 and CARD2_N == 120 + CARD2_SHIFT)
YEARS0 = 2024                                  # years frame 0 (2012: t in (2012, 2012 + 1/15])
CLOSE_W_A15, CLOSE_W_CITY, CLOSE_REF_W, CLOSE_REF_R = 6800.0, 3399.0, 18_000.0, 1.0
MAP_FROM_M, BUILDINGS_FROM_M, NAMES_A_FROM_M = 60_000.0, 24_000.0, 2 * 6800.0
DARK = "#3a3a3a"
CLS = ["other", "hybrid", "bev"]
COLOURS = {"other": "#1b3a6b", "hybrid": "#f47230", "bev": "#00b894"}
K_CHANGES, K_RETIRE, MAX_PULSES = 121, 156, 40
PULSE_FRAMES, PULSE_A = bv.PULSE_FRAMES, bv.PULSE_A          # 8 frames, 4 x (the posted pulse rule)
LABEL_CENTRE = (787.0, 243.0)                                # the owner's place for the « A-15 » label (section 14)
END_YEAR, TOTAL_2025, BASE_FADE = 2066, 2_577_078, 2_562_510     # the fade-out follows the 2,562,510 vehicles under 40 (19)
A15_POSTED = "#d9480f"                                       # the posted A-15 orange (render_region_stills.A15_COLOUR)
EXITS = CLASSES / "dot_exits_age40.parquet"
AGE40 = ENH / "age40"
FADE_IN = 15                                                 # frames: legend, notes, names block, flash lines
LIFE_LINE_NEW = "nées en 1969" if FR else "born in 1969"   # section 28's line (builder VF: its French words checked in French)
FUT_LABELS_IN = FADEHOLD0 + 30                              # builder VF (French): the strip's future labels fade in over 4459-4473, the
#                                                              strip being fully widened from 4458 (u = 1); English: with the lines (u)
STILL_FRAMES = [4128, 4136, 4200, 4420, 4428, 4429, 4488, 4489, 4800, 5103, 5104, 5298, 5299, 5418]   # builder V4 (section 32)
#               (phase 7's list, for section 27 and 28: 2300, 2323, 2370, 2413, 2443, 2490, 2563, 2570, 2580, 2620, 2683, 2713,
#                2720, 2730, 4600, 4640, 4950, 5100 on the timeline of section 25; in stills_v7/)
NAMES_SWITCH_FRAME_PLAN = 706                  # the narrowing's midpoint (plan frames 661-750): video frame 3420
NAMES_SWITCH = "--names-crossfade" not in ARGS  # section 25: the two street-name sets switch at that ONE frame (default); --names-crossfade: the old cross-fade
CROP_FRAMES = [988, 1963, 1978]
ONSET = {"hybrid": 1964, "bev": 1994}           # section 21: own size, full opacity for 15 frames, then settling over 8 frames
ONSET_FULL, ONSET_SETTLE = 15, 8
EXTRA_STILLS = []
if FR:      # builder VF's brief, plus 2920 (the legend box's check), 4535 (the 2027 milestone with its note) and 4730 (2040's two lines)
    STILL_FRAMES = [0, 100, 200, 1500, 1964, 2010, 2200, 2400, 2600, 2700, 2920, 3000, 3600, 4128, 4200, 4428, 4500, 4535, 4730, 4800,
                    5104, 5250, 5350, 5418]
STILLS_DIRNAME = "stills_fr_v2" if FR else "stills_v8"
assert STILLS.name == STILLS_DIRNAME
INK, GREY, MARK_INK = bv.INK, bv.GREY, "#333333"
LEG_X, LEG_Y, LEG_PX, LEG_PITCH, LEG_SW = SC.LEG_X, SC.LEG_Y, SC.LEG_PX, SC.LEG_PITCH, SC.LEG_SW   # builder C's legend
FUEL_PX, FLASH_PX, FIXED_PX, NOTE_PX, MS_PX, MS_NOTE_PX, LAST_PX = 17, 16, 18, 22, 26, 19, 24
NAME_ROAD_PX, NAME_PLACE_PX = 26, 22
BOX_ALPHA = 0.92
PER_YEAR_POSTED = 15                           # the posted video's frames a year (its markers' fade of 0.6 year = 9 frames)
LOG = []
G = SimpleNamespace()


QUIET = []


def say(s=""):
    if not QUIET:
        print(s, flush=True)
    LOG.append(s)


def ok(cond, msg):
    assert cond, msg
    say(f"ASSERT OK: {msg}")


def ease(u):
    u = float(np.clip(u, 0.0, 1.0))
    return u * u * (3 - 2 * u)


def ramp(f, a, b):
    """0 before frame a, rising linearly to 1 at frame b (a frame a is already above 0)."""
    return float(np.clip((f - a + 1) / (b - a + 1), 0.0, 1.0))


def part_of(f):
    for name, a, b in PARTS:
        if a <= f <= b:
            return name
    raise ValueError(f)


# ------------------------------------------------------------------ the figure class: overlays and checks before saving
class EnhFig(Figure):
    overlay = None          # callable(fig): this video's additions and their checks
    half = False            # save the picture reduced to 960 x 540 (the posted low-resolution pass's way)

    def text(self, x, y, s, *a, **k):
        """Builder VF: in French, the posted frame's right-hand line « largeur de la vue : … km » (posted: 18 px, inline)
        is set at FR_RIGHT_PX, the size the island's and the two-island French renders gave the same line (FR_SIZES,
        « right »): at 18 px it reaches 1,657 px, within the posted check's zone of the north arrow (1,598-1,660 px)."""
        if _LANG_ACTIVE[0] == "fr" and isinstance(s, str) and s.startswith(FR_RIGHT_PREFIX) and abs(k.get("fontsize", 0) - 18 * 72 / DPI) < 1e-9:
            k["fontsize"] = FR_RIGHT_PX * 72 / DPI
        return super().text(x, y, s, *a, **k)

    def savefig(self, fname, *a, **k):
        if _LANG_ACTIVE[0] == "fr":
            fr_fix(self)                # builder VF: the posted frame's two inline English number formats, in French
        if EnhFig.overlay is not None:
            EnhFig.overlay(self)
        if EnhFig.half:
            from PIL import Image
            self.canvas.draw()
            im = Image.fromarray(np.asarray(self.canvas.buffer_rgba())).convert("RGB")
            assert im.size == (W, H)
            im.resize((W // 2, H // 2), Image.LANCZOS).save(fname)
            return None
        return super().savefig(fname, *a, **k)


bv.plt = SimpleNamespace(figure=lambda *a, **k: _plt.figure(*a, FigureClass=EnhFig, **k), close=_plt.close)
bv.A15_COLOUR = DARK


# ------------------------------------------------------------------ text helpers (measured on a probe figure)
_PROBE = {}


def probe():
    if "fig" not in _PROBE:
        f = _plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
        _PROBE["fig"], _PROBE["r"] = f, f.canvas.get_renderer()
    return _PROBE["fig"], _PROBE["r"]


def text_w(s, px, weight="normal"):
    f, r = probe()
    t = f.text(0, 0, s, fontsize=px * 72 / DPI, weight=weight)
    w = t.get_window_extent(r).width
    t.remove()
    return w


def wrap(s, width, px, weight="normal"):
    """Greedy wrap on plain spaces only (a no-break space keeps « 90 % » together); returns the lines."""
    lines, cur = [], ""
    for w in s.split(" "):
        trial = (cur + " " + w).strip(" ")
        if cur and text_w(trial, px, weight) > width:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    return lines


def wrap_balanced(s, width, px, weight="normal"):
    """Breaks on plain spaces only, in the FEWEST lines the greedy wrap needs at this width, placed so that the lines are
    as even as possible: the least sum of squared slack (width less line width) over ALL the lines, the last included,
    so that no word is left alone on the last line (builder V4, for the title card's paragraph). Returns the lines."""
    words = s.split(" ")
    n, m = len(wrap(s, width, px, weight)), len(words)
    lw = {}
    for i in range(m):
        for j in range(i + 1, m + 1):
            w_ = text_w(" ".join(words[i:j]), px, weight)
            if w_ > width and j > i + 1:
                break
            lw[(i, j)] = w_
    inf = float("inf")
    cost = [[inf] * (m + 1) for _ in range(n + 1)]
    back = [[-1] * (m + 1) for _ in range(n + 1)]
    cost[0][0] = 0.0
    for k in range(1, n + 1):
        for j in range(1, m + 1):
            for i in range(j - 1, -1, -1):
                if (i, j) not in lw or lw[(i, j)] > width:
                    break
                c = cost[k - 1][i] + (width - lw[(i, j)]) ** 2
                if c < cost[k][j]:
                    cost[k][j], back[k][j] = c, i
    assert cost[n][m] < inf, ("no balanced wrap in", n, "lines")
    lines, j = [], m
    for k in range(n, 0, -1):
        i = back[k][j]
        lines.append(" ".join(words[i:j]))
        j = i
    assert j == 0
    return lines[::-1]


def block_h(nlines, px):
    """Height in pixels of a wrapped block at line spacing 1.3 (measured once on the probe)."""
    f, r = probe()
    t = f.text(0, 0, "\n".join(["Ag"] * nlines), fontsize=px * 72 / DPI, linespacing=1.3, va="top")
    h = t.get_window_extent(r).height
    t.remove()
    return h


def free_width(y0, y1, x_left):
    """Free width at the left of the territory's outline (wide view), between y0 and y1 (px from the top), as the posted
    markers: 14 px short of the outline."""
    band = G.opx.intersection(shapely.box(0, y0, W, y1))
    xmin = shapely.bounds(band)[0] if not band.is_empty else W
    return float(xmin - 14 - x_left)


def fit_block(s, px, x, y_top=None, y_bottom=None, start=560.0, weight="normal"):
    """Wrap s at the free width left of the territory in the band it occupies (iterated until stable); the block is
    anchored at its top (y_top) or bottom (y_bottom). Returns (lines, width used, top, bottom)."""
    width = start
    for _ in range(12):
        lines = wrap(s, width, px, weight)
        h = block_h(len(lines), px)
        top = y_top if y_top is not None else y_bottom - h
        fw = free_width(top - 4, top + h + 4, x)
        if fw >= width - 0.5:
            return lines, width, top, top + h
        width = fw
    raise AssertionError(("no stable wrap", s[:40]))


# ------------------------------------------------------------------ builder VF: numbers and the language of the posted texts
def NUM(v):
    """A whole number as drawn: « 151,833 » in English, « 151 833 » (narrow no-break space) in French."""
    return S.fmt_int(v) if FR else f"{int(v):,}"


def DEC1(x):
    """One decimal as drawn: « 5.9 » / « 5,9 »."""
    return S.fmt_dec(x, 1) if FR else f"{x:.1f}"


_LANG_ACTIVE = ["en"]                  # the language the posted modules' texts are set in now
FR_RIGHT_PX = 17.5                     # the French right-hand line's size (FR_SIZES « right » of the island's and two-island renders)
FR_RIGHT_PREFIX = S.POSTED["bv.WIDTH"].split("{")[0] if FR else "\0never"
_RIGHT2_EN = re.compile(r"the view is (\d+(?:\.\d+)?) km wide")
_EN_DRAW_FRAME = bv.draw_frame
_POSTED_ATTRS = [(bv, "OPEN_TITLE"), (bv, "OPEN_SUB"), (bv, "OPEN_TITLE_PX"), (bv, "CAPTION"), (bv, "CAPTION_EARLY"), (bv, "CAPTION_1899"),
                 (bv, "FIRST"), (bv, "ST"), (bv, "OFFICE"), (bv, "MARKERS"), (bv, "CLOSE_TEXT"), (bv, "CLOSE_SOURCES"), (bv, "SIGNATURE"),
                 (bv, "draw_frame"), (R1, "CAPTION"), (R1, "SCALE_TEXT"), (R1, "SOURCE"), (R1, "CREDIT"), (R1, "CREDIT_MAP"), (R1, "LEGEND"),
                 (R2, "OUTSIDE_LABEL"), (A, "WRAP_SPLIT")]
_EN_VALUES = {(m.__name__, a_): getattr(m, a_) for m, a_ in _POSTED_ATTRS}     # the posted modules' own (English) values, at import
_G_LANG = {"en": {}, "fr": {}}        # the posted frame code's language-dependent caches (bv._g), kept per language
_G_LANG_KEYS = ("wins", "marker_sizes", "marker_free", "status")
OUTSIDE_LABEL_CHARS = len(_EN_VALUES[("render_region_stills_r2", "OUTSIDE_LABEL")])   # builder VF: the label boxes' size (load_map)
FR_TITLE_MAX_W = W - 120               # the posted make_opening's assert: the title's box 60 px or more from each edge


def _draw_frame_fr(*a, **k):
    """The posted draw_frame with its right-hand line (positional argument 9, « the view is … km wide », written inline by
    the posted draw_year and by this renderer) in French: « largeur de la vue : … km », whole kilometres with fmt_int, a
    decimal with a comma (« 6,8 »)."""
    a = list(a)
    m_ = _RIGHT2_EN.fullmatch(a[9])
    assert m_, ("an unexpected right-hand line", a[9])
    v = m_.group(1)
    a[9] = S.POSTED["bv.WIDTH"].format(w=v.replace(".", ",") if "." in v else S.fmt_int(int(v)))
    return _EN_DRAW_FRAME(*a, **k)


def fr_title_px():
    """The French opening title's size: the largest whole size, at most the English 82 px, whose box fits the posted
    make_opening's limit (60 px from each edge) on one line (the island's French title was reduced the same way)."""
    for px in range(_EN_VALUES[("build_video_region", "OPEN_TITLE_PX")], 14, -1):
        if text_w(S.POSTED["bv.OPEN_TITLE"], px, "bold") <= FR_TITLE_MAX_W:
            return px
    raise AssertionError("no size fits the French title")


def _posted_values(lang):
    if lang == "en":
        return {k: v for k, v in _EN_VALUES.items()}
    P = S.POSTED
    st_en, leg_en, mk_en = _EN_VALUES[("build_video_region", "ST")], _EN_VALUES[("render_region_stills", "LEGEND")], _EN_VALUES[("build_video_region", "MARKERS")]
    if "title_px" not in _G_LANG["fr"]:
        _G_LANG["fr"]["title_px"] = fr_title_px()
    v = {("build_video_region", "OPEN_TITLE"): P["bv.OPEN_TITLE"], ("build_video_region", "OPEN_SUB"): P["bv.OPEN_SUB"],
         ("build_video_region", "OPEN_TITLE_PX"): _G_LANG["fr"]["title_px"], ("build_video_region", "CAPTION"): P["R1.CAPTION"],
         ("build_video_region", "CAPTION_EARLY"): P["bv.CAPTION_EARLY"], ("build_video_region", "CAPTION_1899"): P["bv.CAPTION_1899"],
         ("build_video_region", "FIRST"): P["bv.FIRST"], ("build_video_region", "ST"): {k_: (P["bv.ST"][k_], col, code) for k_, (_, col, code) in st_en.items()},
         ("build_video_region", "OFFICE"): P["bv.OFFICE"], ("build_video_region", "MARKERS"): [(a_, b_, P["bv.MARKERS"][n_]) for a_, b_, n_ in mk_en],
         ("build_video_region", "CLOSE_TEXT"): P["bv.CLOSE_TEXT"], ("build_video_region", "CLOSE_SOURCES"): P["bv.CLOSE_SOURCES"],
         ("build_video_region", "SIGNATURE"): P["bv.SIGNATURE"], ("build_video_region", "draw_frame"): _draw_frame_fr,
         ("render_region_stills", "CAPTION"): P["R1.CAPTION"], ("render_region_stills", "SCALE_TEXT"): P["R1.SCALE_TEXT"],
         ("render_region_stills", "SOURCE"): P["R1.SOURCE"], ("render_region_stills", "CREDIT"): P["R1.CREDIT"],
         ("render_region_stills", "CREDIT_MAP"): P["R1.CREDIT_MAP"],
         ("render_region_stills", "LEGEND"): [(t_, col) for t_, (_, col) in zip(P["R1.LEGEND"], leg_en)],
         ("render_region_stills_r2", "OUTSIDE_LABEL"): P["R2.OUTSIDE_LABEL"], ("render_stills", "WRAP_SPLIT"): " "}
    assert set(v) == set(_EN_VALUES) and len(P["R1.LEGEND"]) == len(leg_en) and len(v[("build_video_region", "MARKERS")]) == 33
    return v


def use_lang(lang):
    """Sets every posted text the posted frame code draws (the module attributes of _POSTED_ATTRS) in `lang`, and swaps
    the posted frame code's language-dependent caches (bv._g: the markers' windows and sizes, the status table). French
    is used only with --lang=fr; English is set back only for the French check of frames 0-1963 (check_reused_frame)."""
    assert lang in ("en", "fr") and (lang == "en" or FR)
    cur = _LANG_ACTIVE[0]
    if lang == cur:
        return
    for k_ in _G_LANG_KEYS:
        if k_ in bv._g:
            _G_LANG[cur][k_] = bv._g.pop(k_)
    vals = _posted_values(lang)
    for m, a_ in _POSTED_ATTRS:
        setattr(m, a_, vals[(m.__name__, a_)])
    _LANG_ACTIVE[0] = lang
    for k_ in _G_LANG_KEYS:
        if k_ in _G_LANG[lang]:
            bv._g[k_] = _G_LANG[lang][k_]
    if hasattr(G, "c"):
        if "status" not in bv._g:
            bv._g["status"] = bv.status_table(G.c.T)
        G.status_posted = dict(bv._g["status"])


if FR:
    # the first automobile's line, broken by hand in three lines as on the island's and two-island French videos
    A._WRAPPED[(S.POSTED["bv.FIRST"], 620, 22, None)] = "\n".join(S.POSTED["bv.FIRST_LINES"])


_FR_BAD = re.compile(r" [:;?!%»]|« ")                      # a plain space before : ; ? ! % » or after «
_EN_NUMBER = re.compile(r"\d,\d{3}(?!\d)|\d\.\d")          # an English thousands separator or decimal point


def _en_only_strings():
    """The English texts of this video that differ from their French: none may be drawn on a French frame."""
    if "en_only" in _G_LANG["fr"]:
        return _G_LANG["fr"]["en_only"]
    out = set()
    for (mn, a_), v in _EN_VALUES.items():
        vals = v if isinstance(v, (list, tuple)) else v.values() if isinstance(v, dict) else [v]
        for x in vals:
            x = x[0] if isinstance(x, tuple) and isinstance(x[0], str) else x[2] if isinstance(x, tuple) and len(x) == 3 and isinstance(x[2], str) else x
            if isinstance(x, str):
                out.add(x)
    out |= {"the view is", "km wide"}                   # the posted right-hand line, written inline
    for name in ("LEGEND", "FUEL_STATUS", "ONSET_LINE", "FADE_CAPTION", "FIXED_LINE", "STRIP_FUTURE", "STRIP_LATEST5", "MILESTONES", "MILESTONES_HEAD",
                 "MILESTONE_NOTE", "LAST_LINES", "CLOSE_ADDED", "CLOSE_SOURCES", "SEG_CAPTION_BEV", "SEG_CAPTION_HYBRID", "SEG_CAPTION_ALL",
                 "CARD2_TITLE", "CARD2_TEXT"):
        v = getattr(S_EN, name)
        stack = [v]
        while stack:
            x = stack.pop()
            if isinstance(x, str):
                out.add(x)
            elif isinstance(x, dict):
                stack += list(x.values())
            elif isinstance(x, (list, tuple)):
                stack += list(x)
    fr_all = set()
    stack = [vars(S)[k_] for k_ in vars(S) if k_.isupper() and not k_.startswith("_")]      # values only (_MARKERS_FR's keys are English)
    while stack:
        x = stack.pop()
        if isinstance(x, str):
            fr_all.add(x)
        elif isinstance(x, dict):
            stack += list(x.values())
        elif isinstance(x, (list, tuple)):
            stack += list(x)
    # a string identical in both languages (« Expo 67 », « OpenMobilityData MTL », « A-15 », the road names) is not English-only;
    # only strings of 8 characters or more are kept (the shortest English texts are words also used in French)
    keep = {x for x in out if len(x) >= 8 and not any(x in f_ for f_ in fr_all) and "{" not in x}
    _G_LANG["fr"]["en_only"] = keep
    return keep


def fr_text_check(texts, where):
    """Every French text drawn: no English text of this video, no plain space before : ; ? ! % » or after «, no English
    number format (map labels from OpenStreetMap are not passed here)."""
    en = _en_only_strings()
    for s in texts:
        if not s.strip():
            continue
        assert not any(x in s for x in en), ("English left on a French frame", where, s[:60], [x for x in en if x in s][:1])
        assert not _FR_BAD.search(s), ("a plain space where French typography wants a narrow no-break one", where, s[:60])
        assert not _EN_NUMBER.search(s), ("an English number format on a French frame", where, s[:60])


def fr_fix(fig):
    """Builder VF, French only: the posted draw_frame writes two numbers inline in the English format: the header's
    number (f"{n:,}", right-aligned) and the strip's tick labels (« 1,000,000 », « 2,000,000 »). Set here in French
    (« 2 562 510 », « 1 000 000 », narrow no-break spaces), each French text asserted to lie within the English text's
    box (the posted overlap checks ran on the English boxes), then the canvas is drawn again."""
    fig.canvas.draw()
    rr = fig.canvas.get_renderer()
    nums = [t for t in fig.texts if re.fullmatch(r"\d{1,3}(?:,\d{3})+", t.get_text())]
    assert len(nums) <= 1, [t.get_text() for t in nums]
    for t in nums:
        e0 = t.get_window_extent(rr)
        t.set_text(t.get_text().replace(",", S.NNBSP))
        e1 = t.get_window_extent(rr)
        assert t.get_horizontalalignment() == "right" and abs(e1.x1 - e0.x1) < 0.5 and e1.x0 >= e0.x0 - 0.5 and e1.y0 >= e0.y0 - 0.5 \
            and e1.y1 <= e0.y1 + 0.5, ("the French number leaves the English number's box", t.get_text())
    if len(fig.axes) > 1:
        sax = fig.axes[1]
        labs = sax.get_yticklabels()
        assert [t.get_text() for t in labs] == ["0", "1,000,000", "2,000,000"], [t.get_text() for t in labs]
        e0 = [t.get_window_extent(rr) for t in labs]
        sax.set_yticklabels(S.POSTED["strip y ticks"])
        labs = sax.get_yticklabels()
        e1 = [t.get_window_extent(rr) for t in labs]
        assert [t.get_text() for t in labs] == S.POSTED["strip y ticks"] and all(
            abs(b.x1 - a.x1) < 0.5 and b.x0 >= a.x0 - 0.5 and abs(b.y0 - a.y0) < 0.5 for a, b in zip(e0, e1)), \
            "the French tick labels leave the English labels' boxes"
    fig.canvas.draw()


if FR:
    use_lang("fr")                         # every posted text in French from here on (switched back only inside check_reused_frame)


def _norm(s):
    return " ".join(s.replace(" ", " ").replace(" ", " ").replace("\n", " / ").split())


def fr_posted_check():
    """French equivalent of the English renderer's « the posted texts, unchanged »: every posted text drawn in French is
    the approved French of the posted region video (region/video/strings_region_fr_draft.md, owner's approval of
    December 9-10, 2026), compared with the typography rule set aside (the draft prints plain spaces), and the markers
    are the posted French island video's (laval/video/strings_fr.py); every French string of this video has the
    typography rule applied (no plain space before : ; ? ! % » or after «)."""
    d = (REGION / "video" / "strings_region_fr_draft.md").read_text(encoding="utf-8")
    rows = {}
    for line in d.splitlines():
        if line.startswith("| ") and not line.startswith(("| key", "|---")):
            cells = [c_.strip() for c_ in line.strip().strip("|").split(" | ")]
            rows[cells[0]] = cells[-1]
    P = S.POSTED
    pairs = {"OPEN_TITLE": P["bv.OPEN_TITLE"], "OPEN_SUB": P["bv.OPEN_SUB"], "CAPTION": P["R1.CAPTION"], "CAPTION_EARLY (to 1906)": P["bv.CAPTION_EARLY"],
             "status ce": P["bv.ST"]["ce"], "status ci": P["bv.ST"]["ci"], "status ie": P["bv.ST"]["ie"], "status cc": P["bv.ST"]["cc"],
             "status ii": P["bv.ST"]["ii"], "OFFICE (1955–1956)": P["bv.OFFICE"].strip(), "LEGEND 1": P["R1.LEGEND"][0], "LEGEND 2": P["R1.LEGEND"][1],
             "LEGEND 3": P["R1.LEGEND"][2], "WIDTH": P["bv.WIDTH"], "OUTSIDE_LABEL": P["R2.OUTSIDE_LABEL"], "CLOSE_TEXT": P["bv.CLOSE_TEXT"],
             "SCALE": P["R1.SCALE_TEXT"], "CAPTION_1899": P["bv.CAPTION_1899"], "FIRST (three lines)": "\n".join(P["bv.FIRST_LINES"]),
             "SOURCE (strip)": P["R1.SOURCE"], "CREDIT (wide)": P["R1.CREDIT"], "CLOSE_SOURCES": P["bv.CLOSE_SOURCES"], "SIGNATURE": P["bv.SIGNATURE"]}
    bad = []
    for k_, v in pairs.items():
        dv = _norm(rows[k_])
        if not (_norm(v) == dv or (dv.startswith(_norm(v) + " (") and "island" in dv[len(_norm(v)):])):
            bad.append(k_)
    cm = _norm(rows["CREDIT_MAP (close)"])
    assert cm.startswith("… ") and cm.endswith(" (two-island's shortened form)")
    tail = cm[2:-len(" (two-island's shortened form)")]
    if not (_norm(P["R1.CREDIT_MAP"]).endswith(" " + tail) and _norm(P["R1.CREDIT_MAP"]).startswith(_norm(P["R1.CREDIT"]).split(" Fond ")[0])):
        bad.append("CREDIT_MAP (close)")
    import strings_fr as SFR_LAVAL                   # the posted French two-island module (laval/video/, on the path through R1)
    mk = [(a_, n_, P["bv.MARKERS"][n_], SFR_LAVAL.MARKERS[(a_, n_)]) for a_, _, n_ in _EN_VALUES[("build_video_region", "MARKERS")]]
    bad += [f"marker {a_} {n_}" for a_, n_, mine, posted in mk if mine != posted]
    strings = []
    stack = [vars(S)[k_] for k_ in vars(S) if k_.isupper() and not k_.startswith("_") and k_ not in ("NNBSP", "NBSP")] + [list(P["bv.MARKERS"].values())]
    while stack:
        x = stack.pop()
        if isinstance(x, str):
            strings.append(x)
        elif isinstance(x, dict):
            stack += list(x.values())
        elif isinstance(x, (list, tuple)):
            stack += list(x)
    typo_bad = [x for x in strings if _FR_BAD.search(x)]
    ok(not bad and not typo_bad and len(mk) == 33 and S.typo(P["bv.OPEN_TITLE"]) == P["bv.OPEN_TITLE"],
       f"French: the {len(pairs) + 1} posted texts drawn in French are the approved French of the posted region video (strings_region_fr_draft.md, "
       f"the typography rule set aside), the 33 markers are the posted French island video's (laval/video/strings_fr.py, « Le Canadien remporte "
       f"la coupe Stanley » for 1993); all {len(strings)} French strings of strings_enhanced_fr.py follow the typography rule (narrow no-break "
       "space before : ; ? ! % » and after «)" + (f"; DIFFERENT: {bad}" if bad else "") + (f"; TYPOGRAPHY: {typo_bad[:3]}" if typo_bad else ""))


# ------------------------------------------------------------------ loading
def load():
    t0 = time.time()
    c = R2.load()
    G.c = c
    G.N = len(c.birth)
    T = c.T
    G.T = T
    G.xl, G.yl, G.m_w = R2.full_view(c)
    G.w_full = G.xl[1] - G.xl[0]
    G.c0 = np.array([(G.xl[0] + G.xl[1]) / 2, (G.yl[0] + G.yl[1]) / 2])
    G.opx = shapely.transform(c.outline.simplify(30), lambda xy: np.column_stack([(xy[:, 0] - G.xl[0]) / G.m_w,
                                                                                    MAP_TOP + (G.yl[1] - xy[:, 1]) / G.m_w]))
    G.op25 = bv.opacity_for(TOTAL_2025)
    # classes (version 2) and retirements (builder C, phase 2)
    E = pd.read_parquet(CLASSES / "dot_class_events_v2.parquet")
    assert list(E.cls.cat.categories) == CLS and (np.diff(E.row.to_numpy()) >= 0).all()
    G.er, G.et = E.row.to_numpy(), E.t.to_numpy()
    G.ec = E.cls.cat.codes.to_numpy().astype(np.int8)
    G.efr = np.ceil(G.et * 15 - 1e-9).astype(np.int64)       # builder C's frame id: t in ((F-1)/15, F/15]
    G.n_events = len(E)
    Rt = pd.read_parquet(EXITS)                             # builder E: t_exit = min(t_leave, the time of reaching 40)
    assert (np.diff(Rt.row.to_numpy()) > 0).all() and np.isfinite(Rt.t_exit.to_numpy()).all()
    G.tleave = np.full(G.N, -np.inf)                        # (the name kept: here it is t_exit, the time of leaving the PICTURE)
    G.tleave[Rt.row.to_numpy()] = Rt.t_exit.to_numpy()
    G.at_start = np.zeros(G.N, dtype=bool)
    G.at_start[Rt.row.to_numpy()[Rt.reason.astype(str).to_numpy() == "age40_at_start"]] = True
    G.alive25 = (c.birth <= 2026.0) & (c.death > 2026.0)
    assert int(G.alive25.sum()) == TOTAL_2025 == len(Rt) and int(G.at_start.sum()) == TOTAL_2025 - BASE_FADE
    assert (G.tleave[G.at_start] == 2026.0).all() and (G.tleave[G.alive25 & ~G.at_start] > 2026.0).all()
    # the fade-out frame from which each dot of 2025 is gone, 15 frames a year (section 20): t_exit in (2026 + k/15,
    # 2026 + (k+1)/15] -> gone from fade-out frame k, video frame FADE0 + k (builder E's frame = ceil((t - 2026) x 15) - 1,
    # builder C's form ceil(t x 15 - 1e-9) - 30391, asserted equal); the 14,568 aged 40 or more (t_exit = 2026.0): k = -1,
    # gone from the opening hold (frame FADEHOLD0)
    G.gone_k = np.where(G.alive25, np.ceil(np.where(G.alive25, G.tleave, 0) * FADE_FPY - 1e-9) - (2026 * FADE_FPY + 1), -10).astype(np.int64)
    e_form = np.ceil((G.tleave[G.alive25 & ~G.at_start] - 2026.0) * FADE_FPY).astype(np.int64) - 1
    assert np.array_equal(e_form, G.gone_k[G.alive25 & ~G.at_start]) and (G.gone_k[G.at_start] == -1).all()
    assert G.gone_k[G.alive25].max() <= FADE_N - 1
    G.gone_sorted = np.sort(G.gone_k[G.alive25])
    G.cls25 = class_at_F(2026 * 15)
    ok(bool((G.cls25[G.alive25] == SC.CLS.index("other")).sum() + 0 >= 0) and
       np.array_equal(G.cls25[Rt.row.to_numpy()], Rt.cls.cat.codes.to_numpy().astype(np.int8)) and list(Rt.cls.cat.categories) == CLS,
       f"the class of every dot of 2025 at 2026.0 (events v2, frame id 30390) equals the cls column of dot_exits_age40.parquet ({TOTAL_2025:,} dots)")
    ok(True, f"dot_exits_age40.parquet: {TOTAL_2025:,} dots of 2025, {int(G.at_start.sum()):,} aged 40 or more (t_exit = 2026.0, gone from frame "
       f"{FADEHOLD0}, fade-out frame -1), {BASE_FADE:,} under 40 with t_exit > 2026.0; exit frame by builder E's formula = builder C's form for all; the last "
       f"leaves on fade-out frame {int(G.gone_k[G.alive25].max())} of 0-{FADE_N - 1}")
    # posted state the posted frame code reads
    bv._g.clear()
    bv._g.update(c=c, status=bv.status_table(T), view=(G.xl, G.yl, G.m_w))
    bv._g["codes"] = [bv._g["status"][y][2] for y in bv.YEARS]
    G.status_posted = dict(bv._g["status"])
    if FR:
        assert _LANG_ACTIVE[0] == "fr" and G.status_posted[2011][0] == S.POSTED["bv.ST"][G.status_posted[2011][3]]
        for k_ in _G_LANG_KEYS:                  # bv._g was cleared above: the French caches are rebuilt from here
            _G_LANG["fr"].pop(k_, None)
            _G_LANG["en"].pop(k_, None)
        fr_posted_check()
    G.plan_years = bv.plan_years(c.vals)
    G.births = np.sort(c.birth)
    G.deaths = np.sort(c.death)
    U.BUILDINGS_BELOW_M = 1e9
    assert R1.A15_COLOUR.lower() == A15_POSTED
    # the « A-15 » label's anchor: builder C's rule (the posted right-aligned label, 9 px left of its anchor, its
    # centre at the owner's place in the wide view)
    wlab = text_w(S.A15, 16, "bold")
    ax_px = LABEL_CENTRE[0] + wlab / 2 + 9
    G.a15_anchor = np.array([G.xl[0] + ax_px * G.m_w, G.yl[1] - (LABEL_CENTRE[1] - MAP_TOP) * G.m_w])
    ps = gpd.GeoSeries(gpd.points_from_xy([R2.START[1]], [R2.START[0]]), crs=4326).to_crs(32188).iloc[0]
    G.a15_anchor_posted = A.rot(np.array([[ps.x, ps.y]]), c.centre)[0]      # the posted label's anchor (the pan's start)
    G.legs = gpd.read_parquet(ENH_CACHE / "legs_ways_32188.parquet")
    G.city_t = shapely.transform(shapely.union_all(G.legs.geometry.values[1:]), lambda q: A.rot(q, c.centre))
    G.city_lines = R1.lines_of(shapely.line_merge(G.city_t) if G.city_t.geom_type != "LineString" else G.city_t)
    load_camera()
    load_pulses()
    load_names()
    load_segment()
    G.fut_years = np.arange(2025, END_YEAR + 1)
    ex = pd.read_csv(AGE40 / "exits_by_year.csv").set_index("year")
    el = pd.read_csv(AGE40 / "expected_lines.csv").set_index("year")
    G.fut_vals = ex.remaining.loc[G.fut_years].to_numpy(dtype=float)        # the dots remaining at each year end (2025: 2,562,510)
    mine = np.array([n_fade(-1)] + [n_fade(FADE_FPY * (y - 2026) + FADE_FPY - 1) for y in G.fut_years[1:]], dtype=float)
    ok(np.array_equal(mine, G.fut_vals) and G.fut_vals[0] == BASE_FADE and G.fut_vals[-1] == 0,
       f"the strip's main future line = exits_by_year.csv's remaining at every year end 2025-2066 = the dots drawn on each year's last "
       f"fade-out frame (2025: {int(G.fut_vals[0]):,}, the opening hold; 2047: {int(G.fut_vals[22]):,}; 2066: {int(G.fut_vals[-1])})")
    G.l5_vals = el.latest5_age40.loc[G.fut_years].to_numpy()
    G.pooled_expected = el.pooled_age40.loc[G.fut_years].to_numpy()
    G.osm = None
    say(f"   loaded: {G.N:,} rows of dots, {G.n_events:,} class events, {len(Rt):,} exits ({time.time()-t0:.0f} s)")


def class_at_F(F):
    """The class code of every row at frame id F (builder C's rule: the class of the row's last event with frame id <= F;
    a frame id is ceil(t x 15 - 1e-9)); « other » (0) before its first event."""
    sel = G.efr <= F
    r_, c_ = G.er[sel], G.ec[sel]
    last = np.r_[r_[1:] != r_[:-1], True] if len(r_) else np.zeros(0, bool)
    state = np.zeros(G.N, dtype=np.int8)
    state[r_[last]] = c_[last]
    return state


def n_fade(k):
    """Dots of 2025 still drawn at fade-out frame k (gone from frame gone_k on); k = -1: the opening hold (the 14,568 aged
    40 or more already gone)."""
    return int(TOTAL_2025 - np.searchsorted(G.gone_sorted, k, side="right"))


def n_alive(t):
    return int(np.searchsorted(G.births, t, side="right") - np.searchsorted(G.deaths, t, side="right"))


def load_camera():
    cp = pd.read_csv(PATHDIR / "camera_plan.csv")
    G.cp = cp
    assert len(cp) == 1415 and list(cp.frame) == list(range(1415))
    rot = A.rot(cp[["cx", "cy"]].to_numpy(dtype=np.float64), G.c.centre)
    dmax = float(np.abs(rot - cp[["cx_turned", "cy_turned"]].to_numpy()).max())
    ok(dmax < 0.02, f"camera_plan.csv: its turned centres equal the posted turn of its EPSG:32188 centres (largest difference {dmax:.3f} m)")
    G.cam = np.column_stack([cp.cx_turned.to_numpy(), cp.cy_turned.to_numpy(), cp.width_m.to_numpy()])
    end = G.cam[-1]
    ok(abs(end[2] - G.w_full) < 1.0 and np.hypot(*(end[:2] - G.c0)) < 0.05,
       f"camera_plan.csv, plan frame 1414: the whole-territory view of the posted video (width {end[2]:,.2f} m against {G.w_full:,.2f}; "
       f"centre {np.hypot(*(end[:2] - G.c0)):.3f} m from it); that frame is given the posted view exactly (as the posted zoom out's last frame)")
    G.cam[-1] = [G.c0[0], G.c0[1], G.w_full]
    G.cam_path = G.cam.copy()
    apply_hold_offset()


# ------------------------------------------------------------------ the hold before the pan: the camera offset (section 26)
HOLD_PLAN = (180, 239)                          # plan frames of the hold before the pan (video 2894-2953)
OFFSET_IN, OFFSET_OUT = (120, 179), (240, 299)  # eased in over the zoom in's last 60 frames, out over the pan's first 60
LEGEND_BOX_CLOSE = (18.0, 140.0, 510.3, 290.2)  # the legend's white box in the close views (measured on frame 2920; asserted at draw)


def legend_box_close():
    """The legend's white box in the close views. English: LEGEND_BOX_CLOSE (measured on frame 2920). French (builder
    VF): measured on a probe figure with the overlay's own texts (the three labels and the fuel line of 2025, as
    add_text draws them), by the overlay's rule (10 px left, 6 px up, 12 px right, 8 px down of the texts); asserted equal
    to the box drawn on frame 2920 when that still is drawn."""
    if not FR:
        return LEGEND_BOX_CLOSE
    if "legend_box" not in _G_LANG["fr"]:
        L = layout()
        fig = _plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
        mine = []
        for i, k in enumerate(CLS):
            add_text(fig, mine, L.leg_label_x, L.swatch_y[i], S.LEGEND[k], LEG_PX, 1.0, va="center")
        add_text(fig, mine, LEG_X, L.fuel_y, "\n".join(L.fuel_lines[fuel_text(2025)]), FUEL_PX, 1.0, color=GREY)
        fig.canvas.draw()
        ext = [t.get_window_extent(fig.canvas.get_renderer()) for t in mine]
        _plt.close(fig)
        box = (LEG_X - 10, LEG_Y - 6, max(e.x1 for e in ext) + 12, max(H - e.y0 for e in ext) + 8)
        _G_LANG["fr"]["legend_box"] = tuple(round(float(v), 1) for v in box)
    return _G_LANG["fr"]["legend_box"]
NAMES_BOX = (16.0, 783.6, 589.8, 874.0)         # the names block's box
CLUSTER_LINK_M, CLUSTER_MARGIN_PX = 60.0, 20


def hold_cluster():
    """The housing development cut by the top-left edge of the hold's view (rue de la Randonnée, chemin de la Rivière-
    du-Nord): the dots of the end of 2025 linked to one another within 60 m (connected components of the 60 m graph) in a
    box around the view's upper left, keeping the components of 20 dots or more that have dots both inside the view and
    above its top edge."""
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    c = G.c
    cx, cy, w = G.cam_path[HOLD_PLAN[0]]
    xlim, ylim = bv.view_of((cx, cy), w)
    m = w / bv.MAP["width"]
    px = (c.dxy[:, 0] - xlim[0]) / m
    py = MAP_TOP + (ylim[1] - c.dxy[:, 1]) / m
    idx = np.flatnonzero(G.alive25 & (px > -400) & (px < 900) & (py > MAP_TOP - 900) & (py < 600))
    pairs = cKDTree(c.dxy[idx]).query_pairs(CLUSTER_LINK_M, output_type="ndarray")
    g = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(idx), len(idx)))
    _, lab = connected_components(g, directed=False)
    keep = []
    for k in np.unique(lab):
        mem = idx[lab == k]
        if len(mem) >= 20 and ((py[mem] >= MAP_TOP) & (px[mem] >= 0) & (px[mem] <= W)).any() and (py[mem] < MAP_TOP).any():
            keep.append(k)
    rows = idx[np.isin(lab, keep)]
    return rows, px[rows], py[rows], m


def apply_hold_offset():
    """The smallest offset (in px of the hold's view; content to the right and down = the camera to the left and up)
    that puts every dot of the development inside the map box with 20 px of margin, clear by 20 px of the legend's box and
    of the names block, the pan's start point staying 60 px inside the map box (2 px grid, the smallest Euclidean length).
    Cached in pan_start_offset.csv; applied to the camera with smoothstep weights."""
    f_ = HERE / "pan_start_offset.csv"
    rows, X, Y, m = hold_cluster()
    if f_.exists():
        T_ = pd.read_csv(f_)
        dx, dy = int(T_.dx_px.iloc[0]), int(T_.dy_px.iloc[0])
    else:
        M = CLUSTER_MARGIN_PX

        def fits(dx, dy, boxes):
            x, y = X + dx, Y + dy
            if not (x.min() >= M and x.max() <= W - M and y.min() >= MAP_TOP + M and y.max() <= MAP_BOTTOM - M):
                return False
            sx, sy = W / 2 + dx, (MAP_TOP + MAP_BOTTOM) / 2 + dy
            if not (60 <= sx <= W - 60 and MAP_TOP + 60 <= sy <= MAP_BOTTOM - 60):
                return False
            return not any(((x >= b[0] - M) & (x <= b[2] + M) & (y >= b[1] - M) & (y <= b[3] + M)).any() for b in boxes)

        res = {}
        for name, boxes in (("map box only (names block kept clear)", [NAMES_BOX]), ("also clear of the legend", [NAMES_BOX, LEGEND_BOX_CLOSE])):
            best = None
            for dx in range(0, 1001, 2):
                for dy in range(0, 701, 2):
                    if (best is None or dx * dx + dy * dy < best[0]) and fits(dx, dy, boxes):
                        best = (dx * dx + dy * dy, dx, dy)
            res[name] = best[1:]
        (dx0, dy0), (dx, dy) = res["map box only (names block kept clear)"], res["also clear of the legend"]
        pd.DataFrame([dict(choice="chosen: also clear of the legend", dx_px=dx, dy_px=dy, camera_left_m=round(dx * m, 1), camera_up_m=round(dy * m, 1)),
                      dict(choice="map box only (names block kept clear)", dx_px=dx0, dy_px=dy0, camera_left_m=round(dx0 * m, 1), camera_up_m=round(dy0 * m, 1))]
                     ).assign(cluster_dots=len(rows), cluster_px_x=f"{X.min():.0f} to {X.max():.0f}", cluster_px_y=f"{Y.min():.0f} to {Y.max():.0f}",
                              link_m=CLUSTER_LINK_M, margin_px=CLUSTER_MARGIN_PX, metres_a_px=round(m, 4)).to_csv(f_, index=False)
    G.hold_offset = (dx, dy, dx * m, dy * m)
    G.hold_cluster = rows
    wgt = np.zeros(len(G.cam))
    for p_ in range(len(G.cam)):
        if OFFSET_IN[0] <= p_ <= OFFSET_IN[1]:
            wgt[p_] = ease((p_ - OFFSET_IN[0] + 1) / 60)
        elif HOLD_PLAN[0] <= p_ <= HOLD_PLAN[1]:
            wgt[p_] = 1.0
        elif OFFSET_OUT[0] <= p_ <= OFFSET_OUT[1]:
            wgt[p_] = 1 - ease((p_ - OFFSET_OUT[0] + 1) / 60)
    G.cam_offset_w = wgt
    G.cam[:, 0] = G.cam_path[:, 0] - wgt * dx * m           # the camera to the left (turned metres)
    G.cam[:, 1] = G.cam_path[:, 1] + wgt * dy * m           # and up: the content moves right and down on the screen
    say(f"   the hold before the pan: the development (rue de la Randonnée, chemin de la Rivière-du-Nord) = {len(rows):,} dots linked within "
        f"{CLUSTER_LINK_M:g} m, at px x {X.min():.0f} to {X.max():.0f}, y {Y.min():.0f} to {Y.max():.0f} in the path's view; offset {dx} px right and "
        f"{dy} px down on the screen = the camera {dx * m:,.0f} m left and {dy * m:,.0f} m up (turned axes), eased in over plan frames 120-179 "
        f"(video 2834-2893), held over 180-239 (2894-2953), eased out over 240-299 (2954-3013)")



def load_pulses():
    # onset (data time 2012.0, frame id 30180): every hybrid dot pulses at frame 1964, every battery-electric one at 1994
    st = class_at_F(2012 * 15)
    alive11 = (G.c.birth <= 2012.0) & (G.c.death > 2012.0)
    G.onset_rows = {q: np.flatnonzero(alive11 & (st == CLS.index(q))) for q in ("hybrid", "bev")}
    # changes to hybrid or bev after the onset, 2012-2025: the K-th, 2K-th, ... in order of (t, row); start frame by
    # builder C's rule (frame id ceil(t x 15 - 1e-9); years frame j = id - (2012 x 15 + 1); video frame 2024 + j)
    sel = np.flatnonzero((G.ec > 0) & (G.et > 2012.0))
    order = np.lexsort((G.er[sel], G.et[sel]))
    sel = sel[order]
    rank = np.arange(1, len(sel) + 1)
    p = sel[(rank % K_CHANGES) == 0]
    G.cp_rows, G.cp_cls = G.er[p], G.ec[p]
    G.cp_j0 = G.efr[p] - (2012 * 15 + 1)
    assert (G.cp_j0 >= 0).all() and (G.cp_j0 <= 209).all()
    per = np.bincount(G.cp_j0, minlength=210)
    chk = pd.read_csv(ENH / "colour" / "pulses_by_year_v2.csv").set_index("year")
    mine = {y: int(per[(y - 2012) * 15:(y - 2011) * 15].sum()) for y in range(2012, 2026)}
    ok(all(mine[y] == int(chk.pulses[y]) for y in mine) and int(chk.K.iloc[0]) == K_CHANGES and per.max() <= MAX_PULSES,
       f"(on record only, NOT drawn: section 21) change pulses: one for every K = {K_CHANGES} (pulses_by_year_v2.csv), {int(per.sum()):,} in 2012-2025, at most {per.max()} "
       f"starting on one frame; by year identical to builder C's table ({', '.join(f'{y} {mine[y]}' for y in (2012, 2017, 2024, 2025))})")
    G.change_pulses_by_year = mine
    # the fade-out has NO flash (section 20, point 8): no retirement pulse is selected
    G.rp_rows, G.rp_k0, G.rp_cls = np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0, np.int8)


def load_names():
    """Names along the path (builder P's names_along_path.csv): the states P kept by the half-second rule (column
    kept_by_half_second_proposal, the list the owner ruled on: « should be hidden »), one road line and one place line."""
    nm = pd.read_csv(PATHDIR / "names_along_path.csv")
    kept = nm[nm.kept_by_half_second_proposal.eq("yes")].reset_index(drop=True)
    G.names_all = nm
    seq = []
    for r in kept.itertuples():
        place = (S.PLACE_IN_BOROUGH.format(borough=r.borough, municipality=r.municipality) if isinstance(r.borough, str) and r.borough
                 else S.PLACE.format(municipality=r.municipality))
        seq.append((int(r.frame), S.ROADS[r.road], place))
    G.names_seq = seq
    # each name, as displayed, lasts at least half a second (15 frames); the hold after the pan ends at plan frame 1234
    for idx in (1, 2):
        runs, cur, start = [], None, None
        for f in range(180, 1235):
            v = [s for s in seq if s[0] <= f][-1][idx]
            if v != cur:
                if cur is not None:
                    runs.append((cur, start, f - 1))
                cur, start = v, f
        runs.append((cur, start, 1234))
        short = [r for r in runs if r[2] - r[1] + 1 < 15]
        ok(not short, f"names along the path, {'road' if idx == 1 else 'place'} line: {len(runs)} names displayed, each for 15 frames or more "
           f"(shortest {min(r[2]-r[1]+1 for r in runs)} frames: {min(runs, key=lambda r: r[2]-r[1])[0]})")
    hidden = nm[nm.under_half_second.eq("yes")]
    say("   names under half a second in names_along_path.csv (hidden as P's column keeps them): " +
        "; ".join(f"plan {int(r.frame)} {r.municipality}{' / ' + r.borough if isinstance(r.borough, str) else ''} / {r.road} ({int(r.frames_until_next_change)} frames)"
                  for r in hidden.itertuples()))


def load_map():
    """The detailed map of the close views (the posted machinery: R1.load_osm, water, land outside the 82 and its labels)
    and the street names placed ONCE in map coordinates in two sets: A at the 6.8 km scale (zoom in, hold, Autoroute 15),
    B at the 3.4 km scale (from the narrowing to the zoom out)."""
    if G.osm is not None:
        return
    t0 = time.time()
    c = G.c
    boxes, viewsA, viewsB, views30 = [], [], [], []
    for p in range(len(G.cam)):
        cx, cy, w = G.cam[p]
        xl_, yl_ = bv.view_of((cx, cy), w)
        if w <= BUILDINGS_FROM_M + 1:
            cr = R1.unrot(np.array([[xl_[0], yl_[0]], [xl_[1], yl_[0]], [xl_[1], yl_[1]], [xl_[0], yl_[1]]]), c.centre)
            boxes.append((cr[:, 0].min() - 300, cr[:, 1].min() - 300, cr[:, 0].max() + 300, cr[:, 1].max() + 300))
        if w <= 30_000 + 1:
            views30.append((xl_, yl_))
        sp = spec_names(p, switch=False)          # placement domains: the same under both options
        if sp[0] > 0:
            viewsA.append((xl_, yl_))
        if sp[1] > 0:
            viewsB.append((xl_, yl_))
    osm = R1.load_osm(c, boxes[::4] + [boxes[-1]])
    wa = gpd.read_parquet(POSTED_CACHE / "osm_region_water_all_32188.parquet")
    need = shapely.union_all([shapely.box(*b) for b in boxes[::4]]).buffer(25_000)
    water_u = R1.turned(shapely.union_all(wa.geometry.values[wa.intersects(need).to_numpy()]), c.centre)
    bbox = lambda vs: (min(v[0][0] for v in vs), min(v[1][0] for v in vs), max(v[0][1] for v in vs), max(v[1][1] for v in vs))
    strip = bbox(views30)
    outside = shapely.box(*strip).difference(c.outline).difference(water_u)
    parts = [g for g in shapely.get_parts(outside) if g.geom_type == "Polygon" and g.area > 0]
    # labels of the land outside the 82: the posted rule, at the 6.8 km scale, spacing scaled as builder P's (at most 3 an area)
    mA = CLOSE_W_A15 / bv.MAP["width"]
    # builder VF: the labels' boxes are sized by the ENGLISH label's length in both languages, so that the French labels sit at the
    # English places (placed with the French length, one of them fell partly off the frame in the hold before the pan); the
    # French label, drawn, fits inside that box (asserted below)
    lw, lh = 0.60 * 17 * OUTSIDE_LABEL_CHARS * mA, 1.7 * 17 * mA
    if FR:
        _f = _plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
        _t = _f.text(0, 0, R2.OUTSIDE_LABEL, fontsize=17 * 72 / DPI, style="italic", bbox=dict(facecolor="none", pad=3.0))
        _f.canvas.draw()
        _wf = _t.get_bbox_patch().get_window_extent(_f.canvas.get_renderer()).width
        _plt.close(_f)
        ok(_wf <= 0.60 * 17 * OUTSIDE_LABEL_CHARS,
           f"French: the label « {R2.OUTSIDE_LABEL} » with its box ({_wf:.0f} px at 17 px italic) fits the box the English label's length gives "
           f"(0.60 x 17 x {OUTSIDE_LABEL_CHARS} = {0.60 * 17 * OUTSIDE_LABEL_CHARS:.0f} px): the land outside the 82 keeps the English labels' places, "
           "and the street names kept clear of them")
    road = shapely.buffer(shapely.union_all([c.a15, G.city_t]), 300.0)
    # candidates only where a label can be seen whole: inside the views in which set A's names are shown, 80 px in
    vis = shapely.union_all([shapely.box(v[0][0] + 80 * mA, v[1][0] + 80 * mA, v[0][1] - 80 * mA, v[1][1] - 80 * mA) for v in viewsA])
    out_labels, keep = [], []
    for g in sorted([q for q in shapely.get_parts(shapely.union_all(parts).intersection(vis)) if q.geom_type == "Polygon" and q.area > 0],
                    key=lambda g: -g.area):
        if g.area < 3 * lw * lh:
            continue
        shapely.prepare(g)
        gb = g.bounds
        gx, gy = np.meshgrid(np.arange(gb[0] + lw / 2, gb[2] - lw / 2, lw / 4), np.arange(gb[1] + lh, gb[3] - lh, lh))
        if gx.size == 0:
            continue
        bx = shapely.box(gx.ravel() - lw / 2 - 40, gy.ravel() - lh / 2 - 40, gx.ravel() + lw / 2 + 40, gy.ravel() + lh / 2 + 40)
        okk = shapely.contains(g, bx) & ~shapely.intersects(bx, road)
        cand = np.column_stack([gx.ravel(), gy.ravel()])[okk]
        if len(cand) == 0:
            continue
        dedge = shapely.distance(shapely.boundary(g), shapely.points(cand))
        got = []
        for j in np.argsort(-dedge):
            if all(np.hypot(*(cand[j] - q)) >= 7000 * CLOSE_W_A15 / bv.WF for q in got + [np.array(q_) for q_ in out_labels]):
                got.append(cand[j])
            if len(got) == 3:
                break
        for q in got:
            out_labels.append((q[0], q[1]))
            keep.append((q[0] - lw / 2, q[1] - lh / 2, q[0] + lw / 2, q[1] + lh / 2))
    namesA, dropA = U.strip_names(osm, bbox(viewsA), mA, keep_clear=keep)
    namesB, dropB = U.strip_names(osm, bbox(viewsB), CLOSE_W_CITY / bv.MAP["width"], keep_clear=[])
    G.osm, G.out_parts, G.out_labels, G.namesA, G.namesB = osm, parts, out_labels, namesA, namesB
    G.map_log = (f"detailed map: {len(osm.lines):,} lines, " + ", ".join(f"{k} {v:,}" for k, v in osm.polys.kind.value_counts().items()) +
                 f"; land outside the 82 in the strip {outside.area/1e6:.0f} km2, its labels {len(out_labels)}; street names placed once: set A "
                 f"(6.8 km scale) {len(namesA)} (not placed {len(dropA)}), set B (3.4 km scale) {len(namesB)} (not placed {len(dropB)}) ({time.time()-t0:.0f} s)")
    say("   " + G.map_log)


# ------------------------------------------------------------------ per-frame specification (the frame plan)
def spec_names(p, switch=None):
    """(alpha of street-name set A, alpha of set B) at plan frame p (camera_plan.csv). Default: the two sets cross-fade
    over the narrowing (plan frames 661-750); option (--names-switch): set A to plan frame 705, set B from 706, the
    narrowing's midpoint (video frame 3420), with no cross-fade."""
    switch = NAMES_SWITCH if switch is None else switch
    w = G.cam[p][2]
    g = lambda w0: float(np.clip(np.log(w0 / w) / np.log(2.0), 0.0, 1.0))
    if switch:
        a = g(NAMES_A_FROM_M) if p < NAMES_SWITCH_FRAME_PLAN else 0.0
        b = (1.0 if p <= 1234 else g(CLOSE_W_A15)) if p >= NAMES_SWITCH_FRAME_PLAN else 0.0
        return a, b
    a = g(NAMES_A_FROM_M) * (1 - g(CLOSE_W_A15)) if p <= 750 else 0.0
    b = g(CLOSE_W_A15) if p >= 661 else 0.0
    return a, b


def fuel_text(y):
    for a, b, s in S.FUEL_STATUS:
        if a <= y <= b:
            return s
    raise ValueError(y)


def name_state(p):
    """(alpha of the names block, [(road, alpha)], [(place, alpha)]) at plan frame p: the block fades in over the first
    half second of the hold before the pan and out over the first half second of the zoom out; a change of name is a
    fade over 6 frames: the old name out over the three frames before the change, the new one in over the change's frame
    and the two after (never both at once)."""
    blk = ramp(p, 180, 180 + FADE_IN - 1) * (1 - ramp(p, 1235, 1235 + FADE_IN - 1))
    if blk <= 0:
        return 0.0, [], []
    out = []
    for idx in (1, 2):
        vals = []
        seq = [(s[0], s[idx]) for s in G.names_seq]
        runs = []
        for f0, v in seq:
            if runs and runs[-1][1] == v:
                continue
            runs.append((f0, v))
        for i, (f0, v) in enumerate(runs):
            f1 = runs[i + 1][0] if i + 1 < len(runs) else 10 ** 9
            a_in = 1.0 if i == 0 else float(np.clip((p - f0 + 1) / 3, 0, 1))
            a_out = 1.0 - float(np.clip((p - (f1 - 3) + 1) / 3, 0, 1)) if p < f1 else 0.0
            a = a_in * a_out
            if a > 0.001:
                vals.append((v, a))
        out.append(vals)
    return blk, out[0], out[1]


def milestone_windows():
    rows = []
    for year, texts in S.MILESTONES:
        rows.append([str(year), texts[0], float(year), float(year + 3 + 1)])     # the posted rule: end = max(last, first + 3) + 1
    for i, r in enumerate(rows):
        active = [q for q in rows[:i] if q[3] + bv.MARKER_FADE > r[2]]
        while len(active) >= bv.MARKER_MAX:
            oldest = min(active, key=lambda q: q[2])
            oldest[3] = r[2] - bv.MARKER_FADE
            active.remove(oldest)
    return rows


def milestones_at(t):
    """The posted marker rules (fade 0.6 year, slide 5/15 year, at most three) applied to the milestones: (index, alpha,
    push) with push = the number of newer items above it, eased (an item's place is the sum of the newer items' heights
    times their push)."""
    wins = G.ms_wins
    rows = []
    for i, (years, name, start, end) in enumerate(wins):
        beside = any(s2 < start and e2 + bv.MARKER_FADE > start for _, _, s2, e2 in wins)
        fin = (np.clip((t - start - bv.MARKER_SLIDE) / bv.MARKER_LATE_FADE, 0, 1) if beside else np.clip((t - start) / bv.MARKER_FADE, 0, 1))
        a = float(fin * np.clip((end + bv.MARKER_FADE - t) / bv.MARKER_FADE, 0, 1))
        u = float(np.clip((t - start) / bv.MARKER_SLIDE, 0, 1))
        rows.append((i, start, a, u * u * (3 - 2 * u)))
    res = []
    for i, start, a, _ in sorted(rows, key=lambda r: -r[1]):
        if a > 0.02:
            res.append((i, a, [(j, push) for j, s2, _, push in rows if s2 > start]))
    assert len(res) <= bv.MARKER_MAX
    return res


SEG = dict(clear=(2294, 2323), bev=(2324, 2413), bev_hold=(2414, 2443), hybrid=(2444, 2533), hybrid_hold=(2534, 2563),
           other=(2564, 2683), other_hold=(2684, 2713))
SEG_SEED = 20261210


def load_segment():
    """The fuel segment's orders (section 24): one generator, np.random.default_rng(20261210), drawn in this order: a
    permutation of the 2,577,078 dots of the end of 2025 (row order) for the clear, then a permutation of the battery-
    electric dots, of the hybrid dots, of the other dots (each in row order). Classes: version 2 at 2026.0."""
    rng = np.random.default_rng(SEG_SEED)
    rows25 = np.flatnonzero(G.alive25)
    G.clear_perm = rng.permutation(rows25)
    G.class_perm = {q: rng.permutation(rows25[G.cls25[rows25] == CLS.index(q)]) for q in ("bev", "hybrid", "other")}
    G.seg_n = {q: len(G.class_perm[q]) for q in G.class_perm}
    G.seg_pct = {q: 100.0 * G.seg_n[q] / TOTAL_2025 for q in G.seg_n}
    G.clear_sched = clear_schedule()


def clear_schedule():
    """The clear (frames 2294-2323): dots taken away in the clear order, the number shown = the dots drawn, opacity by the
    posted rule; the count at each frame is chosen so that the map's ink (the sum of the dot layer's opacity over the map
    box) falls linearly from its end-of-2025 value to 0 over the 30 frames (a linear count would leave the map looking
    full until the last frames, the posted opacity rule making fewer dots stronger). Cached in fuel_clear_schedule.csv."""
    f_ = HERE / "fuel_clear_schedule.csv"
    if f_.exists():
        T_ = pd.read_csv(f_)
        if int(T_.n_full.iloc[0]) == TOTAL_2025 and len(T_) == 30:
            return T_.n.to_numpy().astype(np.int64)
    c = G.c
    grid = np.unique(np.r_[0, np.round(np.geomspace(50, TOTAL_2025, 48)).astype(np.int64), TOTAL_2025])
    ink = []
    for n in grid:
        m_ = np.zeros(G.N, dtype=bool)
        m_[G.clear_perm[:n]] = True
        lay = A.dot_layer(A.dot_cover(c, m_, G.xl, G.yl, bv.RADIUS), bv.opacity_for(int(n)), edge="linear")
        ink.append(float(lay[..., 3].sum()) if n > 0 else 0.0)
    ink = np.array(ink)
    mono = bool((np.diff(ink) >= -1e-6).all())
    inkm = np.maximum.accumulate(ink)
    target = ink[-1] * (1 - (np.arange(30) + 1) / 30)
    n_ = np.interp(target, inkm, grid.astype(float))
    n_ = np.minimum.accumulate(np.round(n_).astype(np.int64))
    n_[-1] = 0
    pd.DataFrame(dict(frame=np.arange(2294, 2324), n=n_, target_ink=np.round(target, 1), n_full=TOTAL_2025)).to_csv(f_, index=False)
    pd.DataFrame(dict(n=grid, ink=np.round(ink, 1))).to_csv(HERE / "fuel_clear_ink_grid.csv", index=False)
    say(f"   the clear's schedule: map ink at the end of 2025 {ink[-1]:,.0f} (sum of opacity over the map box); ink rises with the number of "
        f"dots {'monotonically' if mono else '(NOT monotonically: the running maximum used)'} over {len(grid)} counts; dots drawn by frame "
        + ", ".join(f"{2294 + i}: {int(v):,}" for i, v in enumerate(n_) if i in (0, 4, 9, 14, 19, 24, 27, 28, 29)))
    return n_


def fuel_segment_row(f):
    """The plan row's fuel-segment fields at frame f."""
    nb, nh, no = G.seg_n["bev"], G.seg_n["hybrid"], G.seg_n["other"]
    d = dict(data_time=2026.0, year_shown=2025, legend_a=1.0, fuel_a=1.0, fuel_text=fuel_text(2025), a15_label_a=1.0,
             class_frame_id=2026 * 15, posted_markers=" | ".join(f"{m_[0]} {m_[1]}" for m_ in bv.markers_at(2026.0)),
             posted_marker_fade=1 - ramp(f, SEG["clear"][0], SEG["clear"][0] + 14))
    if f <= SEG["clear"][1]:
        n = int(G.clear_sched[f - SEG["clear"][0]])
        d.update(fuel_phase="clear", segment_caption="", fuel_bev=-1, fuel_hybrid=-1, fuel_other=-1)
    else:
        if f <= SEG["bev_hold"][1]:
            b_ = int(round(min(1.0, (f - SEG["bev"][0] + 1) / 90) * nb)); h_, o_ = 0, 0
            ph, cap = ("battery-electric added" if f <= SEG["bev"][1] else "battery-electric hold"), S.SEG_CAPTION_BEV
        elif f <= SEG["hybrid_hold"][1]:
            b_, h_, o_ = nb, int(round(min(1.0, (f - SEG["hybrid"][0] + 1) / 90) * nh)), 0
            ph, cap = ("hybrid added" if f <= SEG["hybrid"][1] else "hybrid hold"), S.SEG_CAPTION_HYBRID
        else:
            b_, h_, o_ = nb, nh, int(round(min(1.0, (f - SEG["other"][0] + 1) / 120) * no))
            ph, cap = ("other added" if f <= SEG["other"][1] else "other hold"), S.SEG_CAPTION_ALL
        n = b_ + h_ + o_
        # the colour rule (section 25): hybrid dots ON TOP of battery-electric dots in the battery-electric and hybrid steps;
        # as the « other » dots are added the layer goes linearly from that stacking to the ruled count-weighted mixing
        # (weight (j + 1)/120 on frame j of the other step), the mixing alone from the step's last frame (2683)
        w = 0.0 if f < SEG["other"][0] else min(1.0, (f - SEG["other"][0] + 1) / 120)
        d.update(fuel_phase=ph, segment_caption=cap, fuel_bev=b_, fuel_hybrid=h_, fuel_other=o_, fuel_mix_w=w)
    rows_fade = int(round(bv.MARKER_FADE * PER_YEAR_POSTED))            # 9 frames, the posted markers' fade
    d.update(number_shown=n, dots_drawn=n, dot_opacity=bv.opacity_for(n),
             row_bev_a=0.0, row_hybrid_a=0.0, row_other_a=0.0,          # the rows are DROPPED (section 27, point 5)
             pulse_frame_rule="no pulse: dots appear at their own size (section 24)")
    return d


def segment_mask(r):
    m_ = np.zeros(G.N, dtype=bool)
    if r.fuel_phase == "clear":
        m_[G.clear_perm[:int(r.number_shown)]] = True
    else:
        for q, k in (("bev", "fuel_bev"), ("hybrid", "fuel_hybrid"), ("other", "fuel_other")):
            m_[G.class_perm[q][:int(r[k])]] = True
    return m_


def class_layer(cover, a, colour):
    lay = np.zeros(cover.shape + (4,), dtype=np.float32)
    lay[..., :3] = to_rgb(colour)
    lay[..., 3] = A.dot_layer(cover, a, edge="linear")[..., 3]
    return lay


def layer_fuel(r):
    """The fuel segment's dot layer: the ruled count-weighted mixing (SC.colour_layer) when fuel_mix_w = 1; with w < 1 the
    stacked layer (other at the bottom, battery-electric over it, hybrid on top; each class at the posted opacity of the
    number shown) blended linearly with the mixing: rgba = (1 - w) stacked + w mixed (section 25)."""
    c = G.c
    drawn = segment_mask(r)
    a = bv.opacity_for(int(r.number_shown))
    covers = [A.dot_cover(c, drawn & (G.cls25 == q), G.xl, G.yl, bv.RADIUS) for q in range(3)]
    mixed = SC.colour_layer(covers, a)
    w = float(r.fuel_mix_w) if r.fuel_phase != "clear" else 1.0
    if w >= 1.0:
        layer = mixed
    else:
        stacked = class_layer(covers[0], a, COLOURS["other"])
        stacked = over(stacked, class_layer(covers[2], a, COLOURS["bev"]))
        stacked = over(stacked, class_layer(covers[1], a, COLOURS["hybrid"]))
        layer = ((1 - w) * stacked + w * mixed).astype(np.float32)
    return layer, int(drawn.sum()), np.bincount(G.cls25[drawn], minlength=3), 0


# ------------------------------------------------------------------ the bar panel of the fuel segment (section 27)
# Phase 7, finished by builder V3 (December 11, 2026): V2's constants, axis_top and bar_panel_row kept; the ticks, the
# labels' opacity, the drawing and its checks rewritten (see V2_report.md, phase 7).
PANEL_X0, PANEL_TOP, PANEL_BOTTOM = 112, 920, 1012          # the bars' axes: the strip's left edge and baseline; 92 px tall
PANEL_H = PANEL_BOTTOM - PANEL_TOP
SLOT_X0, SLOT_W, BAR_W = 152, 290, 96                       # three slots of 290 px from x 152; bars 96 px wide
PANEL_X1 = SLOT_X0 + 3 * SLOT_W                             # the panel axes' right edge (x 1022)
AXIS_TOP_MIN, AXIS_HEADROOM = 160_000, 1.01                 # the axis top: 160,000, or 1.01 x the « other » bar when larger
PANEL_IN, PANEL_OUT, SLIDE0, SLIDE_N = (2294, 2323), (2714, 2728), 2564, 15
TICK_STEPS, TICK_MIN_GAP = (1, 2, 2.5, 5), 25.0             # round steps; ticks at least 25 px apart (a 15 px label is about 18 px tall)
TICK_FADE, LABEL_FADE = 4, 4                                # frames: see panel_plan
BAR_PX, LABEL_GAP, NAME_GAP = 15, 3, 4                      # the panel's text size (the strip's); px from a bar's top to its count, from the baseline to its name


def axis_top(v_other):
    return float(max(AXIS_TOP_MIN, AXIS_HEADROOM * v_other))


def axis_step(top):
    """The smallest round step (1, 2, 2.5 or 5 x 10^k) whose ticks are at least TICK_MIN_GAP px apart on the 92 px axis."""
    for k in range(3, 8):
        for m_ in TICK_STEPS:
            step = int(round(m_ * 10 ** k))
            if step / top * PANEL_H >= TICK_MIN_GAP:
                return step
    raise ValueError(top)


def axis_ticks(top):
    """Every multiple of the step from 0 to the axis top."""
    step = axis_step(top)
    return [i * step for i in range(int(top // step) + 1)]


def bar_x(q, slide):
    """A bar's centre (px): « other » in slot 0; battery-electric from slot 0 and hybrid from slot 1, each moved right by
    one slot as the slide goes from 0 to 1."""
    c0 = SLOT_X0 + SLOT_W * 0.5
    return {"other": c0, "bev": c0 + slide * SLOT_W, "hybrid": c0 + SLOT_W + slide * SLOT_W}[q]


def bar_count_text(v):
    return S.BAR_COUNT.format(n=NUM(v), pct=DEC1(100.0 * v / TOTAL_2025))          # builder VF: French formats in French


def parse_ticks(s):
    return [(int(a), float(b)) for a, b in (p.split(":") for p in str(s).split())] if isinstance(s, str) and s.strip() else []


def bar_panel_row(f, row):
    """The bar panel's fields at frame f: the strip's and the panel's opacity, the three bars' values (the dots of each
    class drawn on that frame), the slide of the two small bars, the axis top."""
    if f < PANEL_IN[0] or f > PANEL_OUT[1]:
        return dict(strip_a=1.0, panel_a=0.0, strip_text_a=1.0, panel_text_a=0.0, bar_bev=0, bar_hybrid=0, bar_other=0, bar_slide=0.0,
                    bar_axis_top=0.0)
    if f <= PANEL_IN[1]:
        sa = 1 - (f - (PANEL_IN[0] - 1)) / 30
    elif f < PANEL_OUT[0]:
        sa = 0.0
    else:
        sa = (f - (PANEL_OUT[0] - 1)) / 15
    if f < PANEL_OUT[0]:
        vb, vh, vo = max(0, int(row["fuel_bev"])), max(0, int(row["fuel_hybrid"])), max(0, int(row["fuel_other"]))
    else:
        vb, vh, vo = G.seg_n["bev"], G.seg_n["hybrid"], G.seg_n["other"]
    slide = 0.0 if f < SLIDE0 else ease((f - (SLIDE0 - 1)) / SLIDE_N)
    # the texts of the two layers do not cross-fade (they would print over one another): each layer's texts are at
    # clip(2 x its opacity - 1): the outgoing layer's texts fade out over the first half of the cross-fade, the incoming
    # layer's fade in over the second half, never both at once; the curves, bars, spines and ticks cross-fade as ruled
    ta = lambda a: float(np.clip(2 * a - 1, 0.0, 1.0))
    return dict(strip_a=float(sa), panel_a=float(1 - sa), strip_text_a=ta(sa), panel_text_a=ta(1 - sa), bar_bev=vb, bar_hybrid=vh, bar_other=vo,
                bar_slide=slide, bar_axis_top=axis_top(vo))


def panel_plan(rows):
    """Second pass over the panel's frames (2294-2728), which needs the frames around each one.
    Ticks: on each frame, the multiples of axis_step(top) from 0 to the top. A value that enters (the axis top passing it,
    or a new step) fades in over TICK_FADE frames (1/4, 2/4, 3/4, 1); a value that will be dropped (a new step) fades out
    over the TICK_FADE frames before (4/5 to 1/5). So every tick shown on a frame belongs to that frame's set, whose
    ticks are 25 px apart or more, and two sets are never shown together (labels can never overlap). A value that is in
    the set for fewer than 2 x TICK_FADE frames (it enters and is dropped at once) is not shown (opacity 0).
    Labels: a bar's name and count fade in over LABEL_FADE frames: battery-electric's from 2324, hybrid's from 2444;
    « other »'s from the first frame of the slide at which both are clear (6 px) of the sliding battery-electric bar and
    of its two labels: until then the « other » bar grows behind the battery-electric bar, unlabelled."""
    fr = list(range(PANEL_IN[0], PANEL_OUT[1] + 1))
    sets = {f: set(axis_ticks(rows[f]["bar_axis_top"])) for f in fr}
    for f in fr:
        parts = []
        for v in sorted(sets[f]):
            g = f
            while g - 1 >= fr[0] and v in sets[g - 1]:
                g -= 1
            h = f
            while h + 1 <= fr[-1] and v in sets[h + 1]:
                h += 1
            a_in = 1.0 if g == fr[0] else min(1.0, (f - g + 1) / TICK_FADE)
            a_out = 1.0 if h == fr[-1] else min(1.0, (h + 1 - f) / (TICK_FADE + 1))
            if g != fr[0] and h != fr[-1] and h - g + 1 < 2 * TICK_FADE:
                a_in = 0.0          # a value in the set for fewer than 8 frames would only blink in and out: not shown
            parts.append(f"{v}:{min(a_in, a_out):.2f}")
        rows[f]["bar_ticks"] = " ".join(parts)
        rows[f]["bar_step"] = axis_step(rows[f]["bar_axis_top"])
    wo, wb = text_w(S.LEGEND["other"], BAR_PX), text_w(S.LEGEND["bev"], BAR_PX)
    wcb = text_w(bar_count_text(G.seg_n["bev"]), BAR_PX)
    clear_from = None
    for f in range(SLIDE0, PANEL_OUT[0]):
        r = rows[f]
        xo, xb = bar_x("other", r["bar_slide"]), bar_x("bev", r["bar_slide"])
        wco = text_w(bar_count_text(int(r["bar_other"])), BAR_PX)
        clear = (xb - wb / 2 >= xo + wo / 2 + 6 and xb - BAR_W / 2 >= xo + wco / 2 + 6 and xb - wcb / 2 >= xo + wco / 2 + 6)
        assert clear or clear_from is None, ("the « other » labels clear, then not clear", f)
        if clear and clear_from is None:
            clear_from = f
    assert clear_from is not None and clear_from <= SLIDE0 + SLIDE_N - 1
    G.other_labels_from = clear_from
    starts = {"bev": SEG["bev"][0], "hybrid": SEG["hybrid"][0], "other": clear_from}
    for f in fr:
        for q, f0 in starts.items():
            rows[f][f"bar_lab_a_{q}"] = 0.0 if f < f0 else min(1.0, (f - f0 + 1) / LABEL_FADE)


def fade_axes(ax, a, text_a=None):
    """Every artist of an axes at opacity a, its texts (legend, tick labels) at text_a (the strip and the bar panel
    cross-fade; their texts are staggered, see bar_panel_row)."""
    text_a = a if text_a is None else text_a
    for ch in ax.get_children():
        try:
            base = ch.get_alpha()
            m_ = text_a if isinstance(ch, matplotlib.text.Text) else a
            ch.set_alpha(m_ if base is None else base * m_)
        except Exception:
            pass
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_alpha(text_a)
    for t in ax.xaxis.get_ticklines() + ax.yaxis.get_ticklines():
        t.set_alpha(a)


def _boxes_meet(e, f_, gap=0.0):
    """Two display boxes overlap (strictly), with gap px added left and right."""
    return not (e.x1 + gap <= f_.x0 or f_.x1 + gap <= e.x0 or e.y1 <= f_.y0 or f_.y1 <= e.y0)


def draw_bar_panel(fig, r):
    """The bars, their axis and their labels, at the panel's opacity; then the checks, on the drawn figure: the axes' box
    on the panel's pixels; every bar's pixel height, top, base, width and centre against its value, the plan's axis top
    and the panel's geometry (computed apart from matplotlib's transform); every tick at its value's pixel, its label
    reading the value, beside its tick and left of the axis, no tick shown that is not in the plan; tick labels at least
    25 px apart and not overlapping; each count label just above its own bar, reading its value; each name under its bar;
    no panel text on any bar, no two panel texts overlapping. Returns the visible texts and a record."""
    from matplotlib.patches import Rectangle as Rect
    pa, pta = float(r.panel_a), float(r.panel_text_a)
    top = float(r.bar_axis_top)
    sl = float(r.bar_slide)
    ticks = [(v, a) for v, a in parse_ticks(r.bar_ticks) if a > 0]
    assert ticks and ticks[0] == (0, 1.0), ("the axis has no 0 at full opacity", int(r.frame), r.bar_ticks)
    bax = fig.add_axes([PANEL_X0 / W, 1 - PANEL_BOTTOM / H, (PANEL_X1 - PANEL_X0) / W, PANEL_H / H])
    bax.set_xlim(PANEL_X0, PANEL_X1)
    bax.set_ylim(0, top)
    bax.set_xticks([])
    bax.set_yticks([v for v, _ in ticks])
    bax.set_yticklabels([NUM(v) for v, _ in ticks])
    bax.tick_params(labelsize=BAR_PX * 72 / DPI, colors=GREY, length=3)            # the strip's style
    for sp_ in ("top", "right"):
        bax.spines[sp_].set_visible(False)
    for sp_ in ("left", "bottom"):
        bax.spines[sp_].set_color("#999999")
        bax.spines[sp_].set_alpha(pa)
    bax.patch.set_alpha(0.0)
    tk = bax.yaxis.get_major_ticks()[:len(ticks)]
    for t_, (_, a) in zip(tk, ticks):
        t_.label1.set_alpha(pta * a)
        t_.tick1line.set_alpha(pa * a)
    texts, rects = [], []
    for q, z in (("other", 2), ("bev", 3), ("hybrid", 3)):       # « other » behind: the two small bars slide off it
        v = int(r[f"bar_{q}"])
        cx = bar_x(q, sl)
        la = pta * float(r[f"bar_lab_a_{q}"])
        hpx = v / top * PANEL_H
        if v > 0:
            rect = Rect((cx - BAR_W / 2, 0), BAR_W, v, facecolor=COLOURS[q], edgecolor="none", zorder=z, alpha=pa)
            bax.add_patch(rect)
            rects.append((q, v, cx, rect))
        if la > 0:
            assert v > 0, ("a label without its bar", int(r.frame), q)
            texts.append(("name", q, v, cx, fig.text(cx / W, 1 - (PANEL_BOTTOM + NAME_GAP) / H, S.LEGEND[q], fontsize=BAR_PX * 72 / DPI,
                                                     color=INK, ha="center", va="top", zorder=22, alpha=la)))
            texts.append(("count", q, v, cx, fig.text(cx / W, 1 - (PANEL_BOTTOM - hpx - LABEL_GAP) / H, bar_count_text(v),
                                                      fontsize=BAR_PX * 72 / DPI, color=INK, ha="center", va="bottom", zorder=22, alpha=la)))
    fig.canvas.draw()
    rr = fig.canvas.get_renderer()
    fr_ = int(r.frame)
    ab = bax.get_window_extent(rr)
    abox = (ab.x0, H - ab.y1, ab.x1, H - ab.y0)
    assert max(abs(a - b) for a, b in zip(abox, (PANEL_X0, PANEL_TOP, PANEL_X1, PANEL_BOTTOM))) < 0.01 and bax.get_ylim() == (0.0, top), \
        ("the panel's axes are not on the panel's pixels", fr_, abox, bax.get_ylim(), top)
    err_bar, hpx_drawn = 0.0, {}
    for q, v, cx, rect in rects:
        e = rect.get_window_extent(rr)
        want = v / top * PANEL_H
        err_bar = max(err_bar, abs(e.height - want), abs((H - e.y1) - (PANEL_BOTTOM - want)), abs((H - e.y0) - PANEL_BOTTOM),
                      abs((e.x0 + e.x1) / 2 - cx), abs(e.width - BAR_W))
        hpx_drawn[q] = e.height
    assert err_bar < 0.01, ("a bar's pixels disagree with its value and the axis", fr_, err_bar)
    shown = [t.get_text() for t in bax.get_yticklabels() if t.get_text()]
    assert shown == [NUM(v) for v, _ in ticks], ("ticks drawn other than the plan's", fr_, shown)
    err_tick, prev = 0.0, None
    tick_texts = []
    for t_, (v, a) in zip(tk, ticks):
        want = PANEL_BOTTOM - v / top * PANEL_H
        y_px = H - bax.transData.transform((PANEL_X0, v))[1]
        err_tick = max(err_tick, abs(y_px - want), abs(t_.get_loc() - v))
        lab = t_.label1
        e = lab.get_window_extent(rr)
        assert lab.get_text() == NUM(v) and H - e.y1 - 0.5 <= want <= H - e.y0 + 0.5 and e.x1 <= PANEL_X0 + 0.5, \
            ("a tick label not beside its tick", fr_, v, (e.x0, H - e.y1, e.x1, H - e.y0), want)
        if prev is not None:
            assert prev[1] - want >= TICK_MIN_GAP - 0.01 and not _boxes_meet(prev[2], e), ("tick labels too close", fr_, prev[0], v)
        prev = (v, want, e)
        if pta * a > 0.02:
            tick_texts.append(lab)
    assert err_tick < 0.01, ("a tick off its value's pixel", fr_, err_tick)
    err_lab = 0.0
    for kind, q, v, cx, t in texts:
        e = t.get_window_extent(rr)
        if kind == "count":
            assert t.get_text() == bar_count_text(v)
            err_lab = max(err_lab, abs((H - e.y0) - (PANEL_BOTTOM - v / top * PANEL_H - LABEL_GAP)), abs((e.x0 + e.x1) / 2 - cx))
        else:
            assert t.get_text() == S.LEGEND[q]
            err_lab = max(err_lab, abs((H - e.y1) - (PANEL_BOTTOM + NAME_GAP)), abs((e.x0 + e.x1) / 2 - cx))
    assert err_lab < 0.6, ("a bar's label off its place", fr_, err_lab)
    vis_texts = [t for *_, t in texts if t.get_alpha() > 0.02] + tick_texts
    for i, t in enumerate(vis_texts):
        e = t.get_window_extent(rr)
        for q, v, cx, rect in rects:
            assert not _boxes_meet(e, rect.get_window_extent(rr)), ("a panel text on a bar", fr_, t.get_text(), q)
        for o in vis_texts[i + 1:]:
            assert not _boxes_meet(e, o.get_window_extent(rr), 4.0), ("two panel texts overlap", fr_, t.get_text(), o.get_text())
        assert H - e.y1 >= MAP_BOTTOM - 0.5 and H - e.y0 <= 1038, ("a bar-panel text leaves the strip's area", fr_, t.get_text()[:30])
    rec = dict(bar_px_err_max=round(err_bar, 4), tick_px_err_max=round(err_tick, 4), bar_label_px_err_max=round(err_lab, 3),
               bar_axis_top_drawn=round(top, 1), bar_ticks_drawn=" ".join(f"{v:,}@{a:.2f}" for v, a in ticks),
               bar_px=" ".join(f"{q} {hpx_drawn[q]:.2f}" for q in ("other", "bev", "hybrid") if q in hpx_drawn),
               panel_texts_shown=len(vis_texts))
    return vis_texts, rec


def build_plan():
    """One row per frame: part, data time, the year and number shown, camera, dot radius and opacity, every overlay's
    alpha, the texts shown, the pulses starting and active. Asserts the timeline and the rules of the brief."""
    c, T = G.c, G.T
    G.ms_wins = milestone_windows()
    rows = []
    for f in range(TOTAL):
        part = part_of(f)
        r = dict(frame=f, seconds=round(f / FPS, 4), part=part, kind="", data_time=np.nan, year_shown=np.nan, number_shown=np.nan,
                 dots_drawn=np.nan, cam_cx_turned=G.c0[0], cam_cy_turned=G.c0[1], width_m=G.w_full, plan_frame=np.nan, dot_radius_px=1.0,
                 dot_opacity=np.nan, map_a=0.0, buildings_a=0.0, names_a_A=0.0, names_a_B=0.0, legend_a=0.0, legend_box_a=0.0,
                 fuel_a=0.0, fuel_text="", flash_changes_a=0.0, flash_retire_a=0.0, onset_line_a=0.0, fixed_line_a=0.0,
                 opening_line_a=0.0, last_lines_a=0.0, names_block_a=0.0, road_shown="", place_shown="", a15_label_a=0.0,
                 strip_xmax=2027.0, future_lines_a=0.0, header_caption="posted", status_line="posted", posted_markers="",
                 posted_marker_fade=1.0, milestones="", change_pulses_starting=0, change_pulses_active=0, retire_pulses_starting=0,
                 retire_pulses_active=0, pulse_frame_rule="", a15_transition_u=1.0, onset_highlight="", fuel_phase="", fuel_bev=0,
                 fuel_hybrid=0, fuel_other=0, segment_caption="", row_bev_a=0.0, row_hybrid_a=0.0, row_other_a=0.0, card_g=0.0,
                 card_phase="", fuel_mix_w=1.0, cam_offset_w=0.0, strip_a=1.0, panel_a=0.0, bar_bev=0, bar_hybrid=0, bar_other=0,
                 bar_slide=0.0, bar_axis_top=0.0, strip_text_a=1.0, panel_text_a=0.0, bar_step=0, bar_ticks="", bar_lab_a_bev=0.0, bar_lab_a_hybrid=0.0, bar_lab_a_other=0.0)
        if FR:
            r["future_labels_a"] = 0.0          # builder VF: the strip's two future labels have their own opacity in French (see layout)
        if part == "reused":
            r["kind"] = "reused"
            r["a15_transition_u"] = 0.0          # the posted orange A-15; its label at the owner's place (re-rendered, section 22)
            r["a15_label_a"] = 1.0
            if f >= 180:      # the posted timeline: years from frame 180; the first automobile's frame (13) held 89 frames
                k = f - 180 if f <= 193 else 13 if f <= 282 else f - 180 - 89
                y, i = 1899 + k // 15, k % 15
                t = y + (i + 1) / 15
                r.update(data_time=t, year_shown=y, number_shown=G.plan_years[k][2] if G.plan_years[k][2] is not None else np.nan,
                         dots_drawn=n_alive(t))
            else:
                r.update(year_shown=1899)
        elif part in ("onset hold", "years 2012-2025", "hold end of 2025"):
            r["kind"] = "wide"
            if part == "onset hold":
                t, y, n, F = 2012.0, 2011, int(T.total[2011]), 2012 * 15
            elif part == "years 2012-2025":
                j = f - YEARS0
                y, i = 2012 + j // 15, j % 15
                yy, t, n = G.plan_years[(y - 1899) * 15 + i]
                assert yy == y and abs(t - (2012 * 15 + j + 1) / 15) < 1e-9
                F = 2012 * 15 + 1 + j
            else:
                t, y, n, F = 2026.0, 2025, int(T.total[2025]), 2026 * 15
            r.update(data_time=t, year_shown=y, number_shown=n, dots_drawn=n_alive(t), dot_opacity=bv.opacity_for(n), class_frame_id=F,
                     legend_a=ramp(f, 1964, 1964 + FADE_IN - 1), fuel_a=ramp(f, 1964, 1964 + FADE_IN - 1), fuel_text=fuel_text(y),
                     onset_line_a=ramp(f, 1964, 1978) * (1 - ramp(f, 2069, 2083)),
                     a15_label_a=1.0, posted_markers=" | ".join(f"{m_[0]} {m_[1]}" for m_ in bv.markers_at(t)),
                     a15_transition_u=ease((f - 1963) / 15))       # section 20 point 4: frames 1964-1978, eased
            if part == "onset hold":
                hl = onset_state(f, bv.opacity_for(n))
                r["onset_highlight"] = " | ".join(f"{q} {len(G.onset_rows[q])} dots at {a_:.4f}" for q, a_ in hl)
                r["pulse_frame_rule"] = ("onset highlight (section 21): every hybrid dot at its own size at full opacity on frames 1964-1978, "
                                         "settling to the wide opacity over 1979-1986; every battery-electric dot likewise, 1994-2008 and "
                                         "2009-2016; no swelling")
            else:
                r["pulse_frame_rule"] = "none: from 2012 a change of class shows as colour alone (section 21)"
        elif part.startswith("fuel segment"):
            r["kind"] = "fuel"
            r.update(fuel_segment_row(f))
        elif part in ("zoom in", "hold before the pan", "pan", "hold after the pan", "zoom out"):
            r["kind"] = "tail"
            p = f - TAIL0
            cx, cy, w = G.cam[p]
            zt = float(np.clip(np.log(G.w_full / w) / np.log(G.w_full / CLOSE_W_A15), 0.0, 1.0))
            fade = lambda w0: float(np.clip(np.log(w0 / w) / np.log(w0 / CLOSE_W_A15), 0.0, 1.0)) if w < w0 else 0.0
            nA, nB = spec_names(p)
            blk, roads, places = name_state(p)
            r.update(data_time=2026.0, year_shown=2025, number_shown=int(T.total[2025]), dots_drawn=TOTAL_2025, plan_frame=p,
                     cam_cx_turned=cx, cam_cy_turned=cy, width_m=w, dot_radius_px=max(1.0, min(2.0, CLOSE_REF_R * math.sqrt(CLOSE_REF_W / w))),
                     dot_opacity=G.op25 + zt * (1 - G.op25), map_a=fade(MAP_FROM_M), buildings_a=fade(BUILDINGS_FROM_M), names_a_A=nA,
                     names_a_B=nB, legend_a=1.0, fuel_a=1.0, fuel_text=fuel_text(2025), names_block_a=blk,
                     road_shown=" | ".join(f"{v} ({a:.2f})" for v, a in roads), place_shown=" | ".join(f"{v} ({a:.2f})" for v, a in places),
                     a15_label_a=float(np.clip(1 - zt / 0.25, 0.0, 1.0)), class_frame_id=2026 * 15,
                     posted_markers="")       # no historical marker after the end-of-2025 hold (the posted rule hides them in the
            #                                      narrow frames; the zoom out's last frame does not bring « 2023 REM opens » back)
            r["legend_box_a"] = BOX_ALPHA * r["map_a"]
            r["cam_offset_w"] = float(G.cam_offset_w[p])
        elif part in ("fade-out opening hold", "fade-out 2026-2066", "last hold"):
            r["kind"] = "fade"
            if part == "fade-out opening hold":
                k, t, y = -1, 2026.0, 2025
            elif part == "fade-out 2026-2066":
                k = f - FADE0
                y, t = 2026 + k // FADE_FPY, (2026 * FADE_FPY + k + 1) / FADE_FPY
            else:
                k, t, y = FADE_N - 1, 2067.0, 2066
            n = n_fade(k)
            u = ease((f - (FADEHOLD0 - 1)) / 30) if f <= FADEHOLD0 + 29 else 1.0
            r.update(data_time=t, year_shown=y, number_shown=n, dots_drawn=n, dot_opacity=G.op25, fade_k=k, legend_a=1.0, fixed_line_a=1.0,
                     opening_line_a=0.0,                       # the opening line is DROPPED (section 25): the title card says it
                     last_lines_a=ramp(f, LAST_HOLD0, LAST_HOLD0 + FADE_IN - 1), a15_label_a=1.0,
                     strip_xmax=2027.0 + u * (END_YEAR + 2 - 2027.0), future_lines_a=u, header_caption=S.FADE_CAPTION, status_line="(dropped)",
                     pulse_frame_rule=("exit at t_exit: the dot is drawn on fade-out frame k while t_exit > 2026 + (k+1)/15, i.e. gone from video frame "
                                       f"{FADE0} + ceil((t_exit - 2026) x 15) - 1 (no flash); aged 40 or more: gone from frame {FADEHOLD0}"))
            if part != "fade-out opening hold":
                r["milestones"] = " | ".join(f"{S.MILESTONES[i][0]} ({a:.2f})" for i, a, _ in milestones_at(t))
            if FR:      # builder VF: placed beside the future lines at the strip's full width, so they fade in once it is widened
                r["future_labels_a"] = ramp(f, FUT_LABELS_IN, FUT_LABELS_IN + FADE_IN - 1)
        elif part == "title card":
            r["kind"] = "card2"
            i = f - CARD2_0
            g = (i + 1) / (CARD2_IN + 1) if i < CARD2_IN else (1.0 if i < CARD2_N - CARD2_OUT else (CARD2_N - i) / (CARD2_OUT + 1))
            r.update(card_g=g, card_phase=("in" if i < CARD2_IN else "hold" if i < CARD2_N - CARD2_OUT else "out"), year_shown=2025,
                     pulse_frame_rule="")
        else:
            r["kind"] = "card"
        rows.append(r)
    P = pd.DataFrame(rows)
    # texts shown
    def texts(r):
        out = []
        for key, col in (("legend", "legend_a"), ("fuel status", "fuel_a"), ("onset line", "onset_line_a"), ("FIXED LINE", "fixed_line_a"),
                         ("fade-out opening line", "opening_line_a"), ("last-hold lines", "last_lines_a"), ("names along the path", "names_block_a"),
                         ("A-15 label", "a15_label_a"), ("strip future lines", "future_lines_a")) + ((("strip future labels", "future_labels_a"),) if FR else ()):
            if r[col] > 0.001:
                out.append(f"{key} {r[col]:.2f}")
        if r["fuel_text"] and r["fuel_a"] > 0:
            out.append(f"« {r['fuel_text']} »")
        if r["posted_markers"]:
            out.append("markers: " + r["posted_markers"])
        if r["milestones"]:
            out.append("milestones: " + r["milestones"])
        if r["kind"] == "fuel":
            out.append(f"caption « {r['segment_caption'] or 'posted caption'} »")
            for q in ("bev", "hybrid", "other"):
                if r[f"row_{q}_a"] > 0.001:
                    out.append(f"row « {seg_row_text(q)} » {r[f'row_{q}_a']:.2f}")
        if r["panel_a"] > 0.001:
            out.append(f"bar panel {r['panel_a']:.2f} (axis to {int(r['bar_axis_top']):,}; ticks {r['bar_ticks']})")
        if r["kind"] == "card":
            out.append("closing card")
        if r["kind"] == "card2":
            out.append(f"TITLE CARD ({r['card_phase']}, {r['card_g']:.3f})")
        return "; ".join(out)
    for i_, row in enumerate(rows):
        row.update(bar_panel_row(row["frame"], row))
    panel_plan(rows)                     # the axis ticks and the bars' labels (section 27), from the frames around each one
    P = pd.DataFrame(rows)
    P["texts_shown"] = P.apply(texts, axis=1)
    G.plan = P
    check_plan(P)
    return P


def check_plan(P):
    ok(len(P) == TOTAL and tuple(b - a + 1 for _, a, b in PARTS) == FROZEN and sum(FROZEN) == TOTAL and
       all(PARTS[i][2] + 1 == PARTS[i + 1][1] for i in range(len(PARTS) - 1)),
       f"the frame plan has {TOTAL:,} frames ({TOTAL/FPS:.3f} s) in the {len(PARTS)} frozen parts " + ", ".join(f"{n} {a}-{b}" for n, a, b in PARTS))
    s25 = {"title card": (4129, 4248), "fade-out opening hold": (4249, 4308), "fade-out 2026-2066": (4309, 4923), "last hold": (4924, 5118),
           "closing card": (5119, 5238)}                                  # section 25's timeline from frame 4129 (master v3)
    pp = {n: (a, b) for n, a, b in PARTS}
    ok(TOTAL == 5419 and abs(TOTAL / FPS - 180.6333) < 1e-3 and all(b <= 4128 for n, a, b in PARTS if n not in s25)
       and pp["title card"] == (4129, 4428) and all(pp[n] == (a + CARD2_SHIFT, b + CARD2_SHIFT) for n, (a, b) in s25.items() if n != "title card")
       and pp["zoom out"] == (3949, 4128),
       "section 32's frozen timeline: frames 0-4128 in the same parts as section 25; the title card 4129-4428 (137.633-147.633 s, was 4129-4248); "
       "fade-out opening hold 4429-4488, fade-out 2026-2066 4489-5103, last hold 5104-5298, closing card 5299-5418 = section 25's parts + 180 "
       "frames, same lengths (60, 615, 195, 120); 5,419 frames, 180.633 s")
    cpp = G.cp.part.to_numpy()
    seg = [(TAIL0 + int(np.flatnonzero(cpp == q).min()), TAIL0 + int(np.flatnonzero(cpp == q).max())) for q in ("zoom in", "pan", "zoom out")]
    holds = np.flatnonzero(cpp == "hold")
    ok(seg == [(2714, 2893), (2954, 3918), (3949, 4128)] and list(TAIL0 + holds) == list(range(2894, 2954)) + list(range(3919, 3949)),
       f"camera_plan.csv (from video frame {TAIL0}): zoom in {seg[0]}, hold 2894-2953, pan {seg[1]} (965 frames), hold 3919-3948, zoom out {seg[2]} = section 24's ranges")
    leg = G.cp.leg.to_numpy()
    starts = {int(L): TAIL0 + int(np.flatnonzero(leg == L).min()) for L in (2, 3, 4, 5)}
    corners = pd.read_csv(PATHDIR / "path_corners.csv")
    say("   legs start (video frame; camera_plan.csv): " + ", ".join(f"leg {L} {v} (plan {v - TAIL0})" for L, v in starts.items()) +
        "; path_corners.csv camera_plan_frame: " + ", ".join(f"corner {int(r.corner)} plan {int(r.camera_plan_frame)}" for r in corners.itertuples()))
    fx = P[(P.frame >= FADEHOLD0) & (P.frame <= CLOSE0 - 1)]
    ok((fx.fixed_line_a == 1.0).all() and (P[(P.frame < FADEHOLD0) | (P.frame > CLOSE0 - 1)].fixed_line_a == 0).all(),
       f"the fixed line is on EVERY frame {FADEHOLD0}-{CLOSE0 - 1} ({len(fx)} frames, full opacity from frame {FADEHOLD0}) and on no other frame")
    lg = P[(P.frame >= 1964) & (P.frame <= CLOSE0 - 1) & (P.kind != "card2")]
    ok((lg.legend_a > 0).all() and (P[(P.frame < 1964) | (P.kind == "card2")].legend_a == 0).all() and (P.loc[1978, "legend_a"] == 1.0)
       and abs(P.loc[1964, "legend_a"] - 1 / 15) < 1e-9,
       f"the legend is present on every frame 1964-{CLOSE0 - 1} except the title card's {CARD2_0}-{CARD2_0 + CARD2_N - 1} (full-frame): it fades in linearly over frames 1964-1978 (1/15 at 1964, full from 1978)")
    fd = P[P.kind == "fade"]
    ok((fd.number_shown == fd.dots_drawn).all() and int(fd.number_shown.iloc[0]) == BASE_FADE and int(fd.number_shown.iloc[-1]) == 0,
       f"fade-out frames: the number shown (header) = the dots drawn on every one of {len(fd)} frames "
       f"({int(fd.number_shown.iloc[0]):,} at frame {FADEHOLD0} to {int(fd.number_shown.iloc[-1]):,} at frame {CLOSE0 - 1})")
    lh = P[P.part == "last hold"]
    ok((lh.dots_drawn == 0).all() and int(P.loc[LAST_HOLD0 - 1, "dots_drawn"]) == 0 and int(P.loc[LAST_HOLD0 - 2, "dots_drawn"]) > 0,
       f"nothing on the map in the last hold (0 dots on all {len(lh)} frames {LAST_HOLD0}-{CLOSE0 - 1}); the last dots are drawn on frame "
       f"{LAST_HOLD0 - 2} ({int(P.loc[LAST_HOLD0 - 2, 'dots_drawn'])} dots), none on {LAST_HOLD0 - 1}, the last frame of 2066")
    ok(int((G.at_start & G.alive25 & (G.gone_k > -1)).sum()) == 0 and all(r.fade_k >= -1 for r in fd.itertuples()),
       f"no dot aged 40 or more at the end of 2025 ({int(G.at_start.sum()):,}, reason age40_at_start) is drawn on any frame from {FADEHOLD0} "
       "(fade-out frame index -1 and later)")
    nf = P[P.frame >= FADEHOLD0]
    ok((nf.change_pulses_active == 0).all() and (nf.retire_pulses_active == 0).all() and (nf.flash_retire_a == 0).all() and len(G.rp_rows) == 0
       and (nf.flash_changes_a == 0).all(),
       f"no flash pulse anywhere in frames {FADEHOLD0}-{TOTAL - 1}, and no flash line (section 20, point 8)")
    ok((fd.status_line == "(dropped)").all(), f"the grey status line is dropped on every frame {FADEHOLD0}-{CLOSE0 - 1} (drawn as an empty text)")
    # no dot drawn whose t_leave <= data time: by frame index (C's rule) and by data time, at every fade-out frame
    bad = 0
    tl = G.tleave[G.alive25]
    gk = G.gone_k[G.alive25]
    for r in fd.itertuples():
        drawn = gk > r.fade_k
        bad += int((drawn & (tl <= r.data_time + 1e-9)).sum())
        bad += int(((~drawn) & (tl > r.data_time + 1e-9)).sum())
    ok(bad == 0, f"no dot is drawn whose t_exit <= the frame's data time, and every dot with t_exit > data time is drawn, on all {len(fd)} "
       "fade-out frames (frame rule and data time agree)")
    ye = P[(P.part == "years 2012-2025") & (((P.frame - YEARS0) % 15) == 14)]
    ok(all(int(r.dots_drawn) == int(r.number_shown) == int(G.T.total[int(r.year_shown)]) for r in ye.itertuples()),
       "at each year end 2012-2025 the dots drawn = the number shown = the table's total")
    ok(abs(P.loc[1963, "data_time"] - 2012.0) < 1e-9 and P.loc[1963, "year_shown"] == 2011 and P.loc[1963, "number_shown"] == G.T.total[2011],
       f"frame 1963 (the last reused frame) is the last frame of 2011 on the posted timeline: data time {P.loc[1963, 'data_time']:.4f}, "
       f"year 2011, {int(P.loc[1963, 'number_shown']):,} shown")
    # pulses' end: every change pulse ends by frame 2241 (inside the end hold), every retirement pulse by frame 4435
    sg = P[P.kind == "fuel"].set_index("frame")
    nb, nh, no = G.seg_n["bev"], G.seg_n["hybrid"], G.seg_n["other"]
    cl = sg.loc[2294:2323, "number_shown"].to_numpy()
    ok(len(sg) == 420 and (np.diff(cl) <= 0).all() and cl[-1] == 0 and (np.diff(sg.loc[2324:2713, "number_shown"].to_numpy()) >= 0).all()
       and sg.loc[2413, "number_shown"] == nb == sg.loc[2443, "number_shown"] and sg.loc[2533, "number_shown"] == nb + nh == sg.loc[2563, "number_shown"]
       and sg.loc[2683, "number_shown"] == TOTAL_2025 == sg.loc[2713, "number_shown"] and (sg.number_shown == sg.dots_drawn).all()
       and [nb, nh, no] == [151_833, 146_334, 2_278_911]
       and [round(G.seg_pct[q], 1) for q in ("bev", "hybrid", "other")] == [5.9, 5.7, 88.4],
       f"the fuel segment (frames 2294-2713, 420): the clear counts down from {int(cl[0]):,} to 0 at 2323; then battery-electric to {nb:,} (2413), "
       f"+ hybrid to {nb + nh:,} (2533), + other to {TOTAL_2025:,} (2683), never falling; the number shown = the dots drawn on every frame; "
       f"the classes of the dots at 2026.0: battery-electric {nb:,} ({G.seg_pct['bev']:.1f} %), hybrid {nh:,} ({G.seg_pct['hybrid']:.1f} %), "
       f"gasoline, diesel and other {no:,} ({G.seg_pct['other']:.1f} %)")
    ok((sg.dot_opacity == [bv.opacity_for(int(v)) for v in sg.number_shown]).all(),
       "in the segment the dots' opacity is the posted rule's for the number shown, on every frame")
    wv = sg.fuel_mix_w
    ok((wv.loc[2324:2563] == 0).all() and (wv.loc[2564:2682] > 0).all() and (wv.loc[2564:2682] < 1).all() and (wv.loc[2683:2713] == 1).all()
       and (np.diff(wv.loc[2564:2683].to_numpy()) > 0).all(),
       "the segment's colour rule: hybrid dots drawn on top of battery-electric dots on 2444-2563 (stacking weight 1); from 2564 the layer "
       "moves linearly from the stacking to the ruled count-weighted mixing ((j + 1)/120 on frame j of the other step), the mixing alone from 2683")
    dx, dy, dxm, dym = G.hold_offset
    rows = G.hold_cluster
    worst = []
    lbox = legend_box_close()          # builder VF: the French legend's box, measured (English: the constant measured on frame 2920)
    for f in range(TAIL0 + HOLD_PLAN[0], TAIL0 + HOLD_PLAN[1] + 1):
        cx_, cy_, w_ = G.cam[f - TAIL0]
        xl_, yl_ = bv.view_of((cx_, cy_), w_)
        m_ = w_ / bv.MAP["width"]
        X = (G.c.dxy[rows, 0] - xl_[0]) / m_
        Y = MAP_TOP + (yl_[1] - G.c.dxy[rows, 1]) / m_
        clear = all(not ((X >= b[0] - CLUSTER_MARGIN_PX) & (X <= b[2] + CLUSTER_MARGIN_PX) & (Y >= b[1] - CLUSTER_MARGIN_PX) &
                         (Y <= b[3] + CLUSTER_MARGIN_PX)).any() for b in (lbox, NAMES_BOX))
        worst.append((X.min(), W - X.max(), Y.min() - MAP_TOP, MAP_BOTTOM - Y.max(), clear))
    wgt = P.set_index("frame").cam_offset_w
    moved = np.flatnonzero(np.abs(G.cam - G.cam_path).max(axis=1) > 1e-9) + TAIL0
    ok(all(min(v[:4]) >= CLUSTER_MARGIN_PX and v[4] for v in worst) and (wgt.loc[2894:2953] == 1).all() and (wgt.loc[2834:2893] > 0).all()
       and (np.diff(wgt.loc[2834:2893].to_numpy()) > 0).all() and (np.diff(wgt.loc[2954:3013].to_numpy()) < 0).all() and wgt.loc[3013] == 0
       and moved.min() == 2834 and moved.max() == 3012 and (G.cam[:, 2] == G.cam_path[:, 2]).all(),
       f"the hold before the pan (2894-2953): all {len(rows):,} dots of the development inside the map box with at least {CLUSTER_MARGIN_PX} px "
       f"(left {min(v[0] for v in worst):.0f}, right {min(v[1] for v in worst):.0f}, top {min(v[2] for v in worst):.0f}, bottom "
       f"{min(v[3] for v in worst):.0f} px) and clear of the legend's box and the names block by {CLUSTER_MARGIN_PX} px; camera offset {dx} px "
       f"right / {dy} px down on the screen = {dxm:,.1f} m left / {dym:,.1f} m up, smoothstep in over 2834-2893, held 2894-2953, out over "
       f"2954-3013 (0 at 3013); the camera differs from the path's only on frames 2834-3012; widths and every other frame unchanged")
    bp = P.set_index("frame")
    seg_ = bp.loc[2294:2713]
    ok(((bp.loc[2294:2728].strip_a + bp.loc[2294:2728].panel_a - 1).abs() < 1e-12).all() and (bp.loc[2324:2713].strip_a == 0).all()
       and bp.loc[2293].strip_a == 1 and bp.loc[2729].strip_a == 1 and bp.loc[2728].strip_a == 1 and (bp.drop(range(2294, 2729)).panel_a == 0).all()
       and (seg_.bar_bev == seg_.fuel_bev.clip(lower=0)).all() and (seg_.bar_hybrid == seg_.fuel_hybrid.clip(lower=0)).all()
       and (seg_.bar_other == seg_.fuel_other.clip(lower=0)).all()
       and (bp.loc[2714:2728, ["bar_bev", "bar_hybrid", "bar_other"]] == [G.seg_n["bev"], G.seg_n["hybrid"], G.seg_n["other"]]).all().all()
       and (bp.loc[2294:2563].bar_axis_top == AXIS_TOP_MIN).all() and bp.loc[2683].bar_axis_top == AXIS_HEADROOM * G.seg_n["other"]
       and (np.diff(bp.loc[2294:2713].bar_axis_top.to_numpy()) >= 0).all() and (bp.loc[2294:2728].bar_axis_top >= bp.loc[2294:2728, ["bar_bev", "bar_hybrid", "bar_other"]].max(axis=1)).all()
       and (bp.loc[2294:2563].bar_slide == 0).all() and bp.loc[2578].bar_slide == 1 and (np.diff(bp.loc[2564:2578].bar_slide.to_numpy()) > 0).all(),
       f"the bar panel: the strip fades out over 2294-2323 as the panel fades in (opacities adding to 1), the panel alone on 2324-2713, the strip "
       f"back over 2714-2728; each bar's value = the dots of its class drawn on that frame (final values on 2714-2728); the two small bars slide "
       f"right over 2564-2578 (smoothstep); the axis top is {AXIS_TOP_MIN:,} to 2563, then max({AXIS_TOP_MIN:,}, {AXIS_HEADROOM} x the « other » bar), "
       f"never falling, ending at {AXIS_HEADROOM * G.seg_n['other']:,.0f}, always above every bar; the three rows of the markers' area dropped")
    ok((P.row_bev_a == 0).all() and (P.row_hybrid_a == 0).all() and (P.row_other_a == 0).all(), "the three rows of figures in the markers' area are dropped (section 27, point 5)")
    ok(all(y != 2047 for y, _ in S.MILESTONES) and not P.milestones.astype(str).str.contains("2047").any()
       and len(S.LAST_LINES) == 3 and LIFE_LINE_NEW in S.LAST_LINES[2] and "1969" in S.LAST_LINES[2] and "1950" not in S.LAST_LINES[2]
       and not any(S.LIFE_LINE_OLD in v for k, v in vars(S).items() if isinstance(v, str) and k != "LIFE_LINE_OLD")
       and not any(S.LIFE_LINE_OLD in x for y, xs in S.MILESTONES for x in xs) and not any(S.LIFE_LINE_OLD in x for x in S.LAST_LINES)
       and list(P.index[P.last_lines_a > 0]) == list(range(LAST_HOLD0, CLOSE0)),
       f"section 28: no 2047 milestone (on no frame); the life-table line « {S.LAST_LINES[2]} » is the third of the three last-hold lines, "
       f"drawn with them (same size and colour, same fade) on frames {LAST_HOLD0}-{CLOSE0 - 1} only; the withdrawn words « {S.LIFE_LINE_OLD} » "
       "are in no string of the video (and are asserted absent from every drawn frame)")
    st, pt = bp.strip_text_a, bp.panel_text_a
    ok(((st * pt) == 0).all() and np.allclose(st, np.clip(2 * bp.strip_a - 1, 0, 1)) and np.allclose(pt, np.clip(2 * bp.panel_a - 1, 0, 1))
       and (st.drop(range(2294, 2729)) == 1).all() and list(pt.loc[2294:2323][pt.loc[2294:2323] > 0].index) == list(range(2309, 2324))
       and list(st.loc[2294:2323][st.loc[2294:2323] > 0].index) == list(range(2294, 2308))
       and list(pt.loc[2714:2728][pt.loc[2714:2728] > 0].index) == list(range(2714, 2721))
       and list(st.loc[2714:2728][st.loc[2714:2728] > 0].index) == list(range(2721, 2729)),
       "the two cross-fades' texts are staggered (never both shown): the strip's texts fade out over 2294-2307 and the panel's fade in over "
       "2309-2323 (none on 2308); the panel's fade out over 2714-2720 and the strip's fade in over 2721-2728; curves, bars, spines and ticks "
       "cross-fade as ruled (opacities adding to 1)")
    # the panel's axis: ticks and their fades (section 27, point 3)
    pf = bp.loc[PANEL_IN[0]:PANEL_OUT[1]]
    bad, changes, worst_gap = [], [], 1e9
    prev_set = None
    for f, r in pf.iterrows():
        tk = parse_ticks(r.bar_ticks)
        vals = [v for v, _ in tk]
        step, top = int(r.bar_step), float(r.bar_axis_top)
        gap = step / top * PANEL_H
        worst_gap = min(worst_gap, gap)
        if (vals != axis_ticks(top) or any(v % step for v in vals) or tk[0] != (0, 1.0) or not all(0 <= a <= 1 for _, a in tk)
                or gap < TICK_MIN_GAP or (step > AXIS_TOP_MIN / 3 and f < 2564)):
            bad.append(f)
        if prev_set is not None and vals != prev_set[1]:
            changes.append((f, prev_set[0], step, prev_set[1], vals))
        prev_set = (step, vals)
    ok(not bad and (pf.bar_axis_top.diff().fillna(0) >= 0).all() and all(c[2] >= c[1] for c in changes)
       and parse_ticks(bp.loc[2563].bar_ticks) == [(0, 1.0), (50_000, 1.0), (100_000, 1.0), (150_000, 1.0)]
       and [v for v, _ in parse_ticks(bp.loc[2683].bar_ticks)] == [0, 1_000_000, 2_000_000]
       and all(a == 1.0 for _, a in parse_ticks(bp.loc[2683].bar_ticks)),
       f"the panel's axis on every frame {PANEL_IN[0]}-{PANEL_OUT[1]}: the ticks are every multiple of the round step (1, 2, 2.5 or 5 x 10^k) "
       f"from 0 to the axis top, the smallest step whose ticks are {TICK_MIN_GAP:.0f} px apart or more (closest {worst_gap:.1f} px); 0 always at full "
       f"opacity; 0, 50,000, 100,000, 150,000 to frame 2563; 0, 1,000,000, 2,000,000 at full opacity from 2683; the step never falls; "
       f"tick sets change on {len(changes)} frames: " + "; ".join(f"{c[0]} step {c[1]:,} -> {c[2]:,}" if c[1] != c[2] else f"{c[0]} {c[4][-1]:,} enters"
                                                                   for c in changes))
    fades_ok, hidden = True, {}
    for f, r in pf.iterrows():
        for v, a in parse_ticks(r.bar_ticks):
            if a == 0.0:
                hidden.setdefault(v, []).append(f)
            elif a < 1.0:
                nxt = bp.loc[f + 1].bar_ticks if f + 1 <= PANEL_OUT[1] else ""
                prv = bp.loc[f - 1].bar_ticks if f - 1 >= PANEL_IN[0] else ""
                leaving = v not in [w for w, _ in parse_ticks(nxt)] or any(w == v and b < a for w, b in parse_ticks(nxt))
                entering = v not in [w for w, _ in parse_ticks(prv)] or any(w == v and b < a for w, b in parse_ticks(prv))
                fades_ok &= leaving or entering
    runs_ok = all(fs == list(range(fs[0], fs[-1] + 1)) and len(fs) < 2 * TICK_FADE and fs[0] > PANEL_IN[0] and fs[-1] < PANEL_OUT[1]
                  and v not in [w for w, _ in parse_ticks(bp.loc[fs[0] - 1].bar_ticks)] and v not in [w for w, _ in parse_ticks(bp.loc[fs[-1] + 1].bar_ticks)]
                  for v, fs in hidden.items())
    ok(fades_ok and runs_ok, f"every tick label below full opacity is either entering (1/4 to 3/4 over the {TICK_FADE} frames after it appears) or "
       f"leaving (4/5 to 1/5 over the {TICK_FADE} frames before it is dropped); no two tick sets are shown on one frame; not shown, being in the set "
       f"for fewer than {2 * TICK_FADE} frames: " + ("; ".join(f"{v:,} on {fs[0]}-{fs[-1]}" for v, fs in sorted(hidden.items())) or "none"))
    la = {q: bp[f"bar_lab_a_{q}"] for q in ("bev", "hybrid", "other")}
    f_o = int(G.other_labels_from)
    ok(all(((la[q].loc[:f0 - 1] == 0).all() and (la[q].loc[f0 + LABEL_FADE - 1:PANEL_OUT[1]] == 1).all()
            and np.allclose(la[q].loc[f0:f0 + LABEL_FADE - 1].to_numpy(), (np.arange(LABEL_FADE) + 1) / LABEL_FADE)
            and (la[q].loc[PANEL_OUT[1] + 1:] == 0).all())
           for q, f0 in (("bev", 2324), ("hybrid", 2444), ("other", f_o)))
       and (bp.loc[2324:2728].bar_bev > 0).all() and (bp.loc[2444:2728].bar_hybrid > 0).all() and (bp.loc[2564:2728].bar_other > 0).all()
       and (bp.loc[2294:2323, ["bar_bev", "bar_hybrid", "bar_other"]] == 0).all().all(),
       f"the bars' labels (name under, count above): battery-electric's fade in over 2324-{2324 + LABEL_FADE - 1}, hybrid's over "
       f"2444-{2444 + LABEL_FADE - 1}, « other »'s over {f_o}-{f_o + LABEL_FADE - 1} (the first frame of the slide at which both are 6 px clear of "
       f"the sliding battery-electric bar and its labels; on 2564-{f_o - 1} the « other » bar grows behind it, unlabelled); no bar during the "
       f"clear (2294-2323); each bar drawn from its first frame (2324, 2444, 2564) to 2728")
    c2 = P[P.kind == "card2"]
    ok(list(c2.frame) == list(range(CARD2_0, CARD2_0 + CARD2_N)) and (c2.fixed_line_a == 0).all() and (c2.legend_a == 0).all()
       and list(c2.card_phase.value_counts().sort_index()) == [CARD2_HOLD, CARD2_IN, CARD2_OUT] == [270, 15, 15] and (c2.card_g > 0).all() and (c2.card_g <= 1).all()
       and list(c2.card_phase) == ["in"] * 15 + ["hold"] * 270 + ["out"] * 15
       and np.allclose(c2.card_g.to_numpy(), np.r_[np.arange(1, 16) / 16, np.ones(270), np.arange(15, 0, -1) / 16]),
       f"the title card on frames {CARD2_0}-{CARD2_0 + CARD2_N - 1} ({CARD2_N} frames, {CARD2_N / FPS:.0f} s; section 32): {CARD2_IN} frames fading in "
       f"from the picture of frame {CARD2_0 - 1} (1/16 to 15/16), {CARD2_HOLD} held ({CARD2_0 + CARD2_IN}-{CARD2_0 + CARD2_IN + CARD2_HOLD - 1}), "
       f"{CARD2_OUT} fading out to the picture of frame {FADEHOLD0} (15/16 to 1/16; {CARD2_0 + CARD2_N - CARD2_OUT}-{CARD2_0 + CARD2_N - 1}); "
       "full-frame (no legend, no fixed line of its own)")
    sw = P[P.frame >= 1964]
    ok((sw.change_pulses_active == 0).all() and (sw.change_pulses_starting == 0).all() and (sw.retire_pulses_active == 0).all()
       and (sw.flash_changes_a == 0).all() and (sw.flash_retire_a == 0).all(),
       f"no pulse or swelling dot and no flash line on any frame 1964-{TOTAL - 1} (sections 21 and 24); the onset highlight draws dots at their own size")
    hl = P.onset_highlight.astype(str)
    hy = [f for f in range(TOTAL) if "hybrid" in hl[f]]
    be = [f for f in range(TOTAL) if "bev" in hl[f]]
    full_h = [f for f in hy if "at 1.0000" in hl[f].split(" | ")[0]]
    ok(hy == list(range(1964, 1986)) and be == list(range(1994, 2016)) and full_h == list(range(1964, 1979)),
       "the onset highlight: hybrid dots at full opacity on frames 1964-1978, settling on 1979-1985, at the wide opacity from 1986 (drawn with "
       "the others); battery-electric dots at full opacity on 1994-2008, settling on 2009-2015, at the wide opacity from 2016")
    tr = P.loc[1963:1979, "a15_transition_u"].to_numpy()
    ok(tr[0] == 0.0 and tr[-2] == 1.0 and tr[-1] == 1.0 and (np.diff(tr) >= 0).all() and 0 < P.loc[1964, "a15_transition_u"] < 0.05,
       f"the A-15 transition runs over frames 1964-1978 (eased: {P.loc[1964, 'a15_transition_u']:.4f} at 1964, "
       f"{P.loc[1971, 'a15_transition_u']:.3f} at 1971, 1 from 1978)")
    if FR:
        fl = P.future_labels_a
        shown = list(P.index[fl > 0])
        ok(shown == list(range(FUT_LABELS_IN, CLOSE0)) and (P.loc[shown, "strip_xmax"] == END_YEAR + 2).all() and (P.loc[shown, "future_lines_a"] == 1).all()
           and P.loc[FUT_LABELS_IN - 1, "future_lines_a"] == 1 and P.loc[FUT_LABELS_IN - 2, "future_lines_a"] < 1
           and np.allclose(fl.loc[FUT_LABELS_IN:FUT_LABELS_IN + FADE_IN - 1].to_numpy(), (np.arange(FADE_IN) + 1) / FADE_IN)
           and (fl.loc[FUT_LABELS_IN + FADE_IN - 1:CLOSE0 - 1] == 1).all(),
           f"French: the strip's two future labels (placed beside the future lines at the strip's full width, see the layout line) are drawn only on "
           f"frames {FUT_LABELS_IN}-{CLOSE0 - 1}, where the strip is at its full width (to {END_YEAR + 2}) and the future lines at full opacity "
           f"(the widening ends on frame {FUT_LABELS_IN - 1}); they fade in over {FUT_LABELS_IN}-{FUT_LABELS_IN + FADE_IN - 1} (1/15 to 1), before "
           f"the fade-out's first frame {FADE0} (English: with the lines, from frame {FADEHOLD0})")


# ------------------------------------------------------------------ the dots
def cover_px(fx, fy, radius, weights=None):
    """A.dot_cover's rule on pixel coordinates (fx, fy already less 0.5), on a crop around the points only: each point
    shared bilinearly among its four nearest pixels, convolved with the posted disc kernel (identical to the full-frame
    computation: the image is zero outside the crop)."""
    hp, wp = bv.MAP["height"], bv.MAP["width"]
    out = np.zeros((hp, wp), dtype=np.float32)
    if len(fx) == 0:
        return out
    k = A.disc_kernel(radius)
    h = k.shape[0] // 2
    ix, iy = np.floor(fx).astype(np.int64), np.floor(fy).astype(np.int64)
    tx, ty = fx - ix, fy - iy
    wgt = np.ones(len(fx)) if weights is None else weights
    x0, x1 = max(0, int(ix.min()) - h - 1), min(wp, int(ix.max()) + h + 3)
    y0, y1 = max(0, int(iy.min()) - h - 1), min(hp, int(iy.max()) + h + 3)
    if x0 >= x1 or y0 >= y1:
        return out
    cw, ch = x1 - x0, y1 - y0
    img = np.zeros(cw * ch)
    for dx, dy, wv in ((0, 0, (1 - tx) * (1 - ty)), (1, 0, tx * (1 - ty)), (0, 1, (1 - tx) * ty), (1, 1, tx * ty)):
        jx, jy = ix + dx, iy + dy
        okk = (jx >= x0) & (jx < x1) & (jy >= y0) & (jy < y1)
        img += np.bincount((jy[okk] - y0) * cw + (jx[okk] - x0), weights=(wv * wgt)[okk], minlength=cw * ch)
    out[y0:y1, x0:x1] = ndimage.convolve(img.reshape(ch, cw).astype(np.float32), k, mode="constant")
    return out


def px_of(rows, xlim, ylim):
    m = (xlim[1] - xlim[0]) / bv.MAP["width"]
    return (G.c.dxy[rows, 0] - xlim[0]) / m - 0.5, (ylim[1] - G.c.dxy[rows, 1]) / m - 0.5


def over(base, top):
    """top over base, both non-premultiplied RGBA float arrays."""
    at, ab = top[..., 3:4], base[..., 3:4]
    a = at + ab * (1 - at)
    rgb = np.where(a > 0, (top[..., :3] * at + base[..., :3] * ab * (1 - at)) / np.where(a > 0, a, 1), base[..., :3])
    return np.concatenate([rgb, a], axis=-1).astype(np.float32)


def pulse_layer(groups):
    """groups: [(rows, radius, alpha, colour)]; the discs at full opacity (times alpha), colours mixed by coverage."""
    hp, wp = bv.MAP["height"], bv.MAP["width"]
    acc = np.zeros((hp, wp), dtype=np.float32)
    rgb = np.zeros((hp, wp, 3), dtype=np.float32)
    for rows, rad, alpha, col, xlim, ylim in groups:
        if len(rows) == 0 or alpha <= 0:
            continue
        fx, fy = px_of(rows, xlim, ylim)
        cv = np.clip(cover_px(fx, fy, rad), 0.0, 1.0) * alpha
        acc += cv
        rgb += cv[..., None] * np.array(to_rgb(col), dtype=np.float32)
    lay = np.zeros((hp, wp, 4), dtype=np.float32)
    pos = acc > 0
    lay[pos, :3] = rgb[pos] / acc[pos, None]
    lay[..., 3] = np.clip(acc, 0.0, 1.0)
    return lay


def pulse_radius(k):
    """The posted pulse rule (draw_year / pulse_factors): radius x (1 + 3 (1 - e)), e = 1 - (1 - k/8)^2, rounded to 0.05 px."""
    e = 1 - (1 - k / PULSE_FRAMES) ** 2
    return float(np.round(bv.RADIUS * (1 + (PULSE_A - 1) * (1 - e)) / 0.05) * 0.05)


def a15_colour(u):
    """The A-15's colour, from the posted orange (u = 0) to the owner's dark grey (u = 1), mixed on the sRGB values."""
    if u >= 1.0:
        return DARK
    a_, b_ = np.array(to_rgb(A15_POSTED)), np.array(to_rgb(DARK))
    return tuple(float(v) for v in a_ + u * (b_ - a_))


def onset_state(f, a):
    """[(class, opacity)] of the onset highlight at frame f (section 21): the class's dots at their own size at full
    opacity for 15 frames from its onset frame, then settling to the wide opacity a over 8 frames (the eighth at a, when
    they are drawn with the others again)."""
    out = []
    for q, f0 in ONSET.items():
        if f0 <= f < f0 + ONSET_FULL:
            out.append((q, 1.0))
        elif f0 + ONSET_FULL <= f < f0 + ONSET_FULL + ONSET_SETTLE - 1:
            out.append((q, onset_opacity(f - (f0 + ONSET_FULL - 1), a)))
    return out


def onset_opacity(k, a):
    """Section 20 point 5: at the onset frame a class's dots are drawn at their own size at full opacity, then settle to the
    wide opacity a over 8 frames (the posted pulse's easing, e = 1 - (1 - k/8)^2)."""
    e = 1 - (1 - k / PULSE_FRAMES) ** 2
    return a + (1 - a) * (1 - e)


def layer_wide(r):
    """The dot layer of a wide frame (onset hold, years, end hold, fade-out): the onset's flash (each dot of the class at
    its own size, full opacity, settling), the change pulses of 2012-2025 (the posted pulse rule, on top); NO flash in the
    fade-out (section 20, point 8)."""
    c = G.c
    xl, yl = G.xl, G.yl
    f = int(r.frame)
    if r.kind == "fade":
        k = int(r.fade_k)
        drawn = G.alive25 & (G.gone_k > k)
        st = G.cls25
        a = G.op25
    else:
        drawn = (c.birth <= r.data_time) & (c.death > r.data_time)
        st = class_at_F(int(r.class_frame_id))
        a = bv.opacity_for(int(r.number_shown))
    base = drawn.copy()
    flash = []
    if r.part == "onset hold":
        for q, ak in onset_state(f, a):
            m_ = np.zeros(G.N, dtype=bool)
            m_[G.onset_rows[q]] = True
            base &= ~m_                                       # drawn on their own, on top, at the highlight's opacity
            flash.append((q, m_, ak))
    covers = [A.dot_cover(c, base & (st == q), xl, yl, bv.RADIUS) for q in range(3)]
    layer = SC.colour_layer(covers, a)
    npulse = 0
    for q, m_, ak in flash:
        cv = A.dot_cover(c, m_, xl, yl, bv.RADIUS)
        top = np.zeros(cv.shape + (4,), dtype=np.float32)
        top[..., :3] = to_rgb(COLOURS[q])
        top[..., 3] = A.dot_layer(cv, ak, edge="linear")[..., 3]
        layer = over(layer, top)
        npulse += int(m_.sum())
    groups = []                                               # no pulse anywhere from frame 1964 (section 21)
    if r.kind == "fade":
        assert not groups and not flash, "a flash in the fade-out"
    npulse += sum(len(g[0]) for g in groups)
    if groups:
        layer = over(layer, pulse_layer(groups))
    return layer, int(drawn.sum()), np.bincount(st[drawn], minlength=3), npulse


# ------------------------------------------------------------------ the layout of this video's texts (computed once)
def layout():
    if hasattr(G, "lay"):
        return G.lay
    L = SimpleNamespace()
    L.swatch_y = [LEG_Y + LEG_PITCH * i + LEG_PITCH / 2 for i in range(3)]
    L.leg_label_x = LEG_X + LEG_SW + 10
    y0 = LEG_Y + 3 * LEG_PITCH + 8
    # years block: the three swatches, then the fuel status line (the last line of the block: no space reserved under
    # it; the flash line is withdrawn, section 21)
    # builder VF, French: the fuel lines are wrapped (greedy, as the English) at most as wide as the English legend box's
    # texts (LEGEND_BOX_CLOSE: 510.3 - 12 - LEG_X = 470.3 px): at the English 506 px the French line of 2025 makes the close
    # views' legend box 534 px wide, over the development the hold before the pan keeps clear (section 26; its camera offset
    # was computed for the English box and is kept); the line of 2025 takes three lines instead of two
    width = (LEGEND_BOX_CLOSE[2] - 12 - LEG_X) if FR else 560.0
    for _ in range(12):
        fl = {s: wrap(s, width, FUEL_PX) for _, _, s in S.FUEL_STATUS}
        hf = max(block_h(len(v), FUEL_PX) for v in fl.values())
        bottom = y0 + hf
        fw = free_width(LEG_Y - 6, bottom + 8, LEG_X)
        if fw >= width - 0.5:
            break
        width = fw
    L.years_width, L.fuel_lines, L.fuel_y, L.years_bottom = width, fl, y0, bottom
    # fade-out block: the fixed line (builder C's place); no flash line in the fade-out (section 20, point 8)
    yfx = LEG_Y + 3 * LEG_PITCH + 12
    width = 560.0
    for _ in range(12):
        fx = wrap(S.FIXED_LINE, width, FIXED_PX)
        hfx = block_h(len(fx), FIXED_PX)
        bottom = yfx + hfx
        fw = free_width(LEG_Y - 6, bottom + 8, LEG_X)
        if fw >= width - 0.5:
            break
        width = fw
    L.fade_width, L.fixed_lines, L.fixed_y, L.fade_bottom = width, fx, yfx, bottom
    # notes of the markers' area (wide view)
    L.onset = fit_block(S.ONSET_LINE, NOTE_PX, bv.MARKER_X, y_bottom=bv.MARKER_Y0 - 22)
    # milestones: a fixed text column after the widest year; the stack's top MS_TOP is set so that the tallest group of
    # items shown together fits above the bottom of the map box
    yw = max(text_w(str(y), MS_PX, "bold") for y, _ in S.MILESTONES)
    L.ms_text_x = bv.MARKER_X + yw + 16 * MS_PX / bv.MARKER_PX           # the posted markers' gap, scaled to the size
    L.ms_gap = 12
    L.ms_head_h = block_h(1, MS_NOTE_PX)
    top_guess = 600.0
    for _ in range(12):
        width = free_width(top_guess - 4, MAP_BOTTOM, L.ms_text_x)
        items = []
        for i, (y, texts) in enumerate(S.MILESTONES):
            rows_, h = [], 0.0
            for s_ in texts:
                lines = wrap(s_, width, MS_PX)
                rows_.append((h, lines))
                h += block_h(len(lines), MS_PX) + 4
            h -= 4
            note = wrap(S.MILESTONE_NOTE, width, MS_NOTE_PX) if i == 0 else []
            hn = block_h(len(note), MS_NOTE_PX) + 4 if note else 0.0
            items.append(dict(rows=rows_, note=note, h=h, hn=hn, tot=h + hn))
        # the largest total of items shown together (sampled at every fade-out frame)
        worst = 0.0
        for k in range(FADE_N):
            t = (2026 * FADE_FPY + k + 1) / FADE_FPY
            act = milestones_at(t)
            worst = max(worst, sum(items[i]["tot"] for i, _, _ in act) + L.ms_gap * max(0, len(act) - 1))
        top = MAP_BOTTOM - 8 - worst
        if abs(top - top_guess) < 0.5:
            break
        top_guess = top
    L.ms_top, L.ms_items, L.ms_width, L.ms_worst = top, items, width, worst
    L.ms_head_y = L.ms_top - L.ms_head_h - 6
    L.opening = fit_block(S.FADE_OPENING, NOTE_PX, bv.MARKER_X, y_bottom=L.ms_head_y - 12)
    # the last-hold lines: three paragraphs since section 28 (the life-table line moved here), 12 px apart, bottom-anchored
    # at the bottom of the map box, wrapped at the free width left of the territory
    width = 560.0
    for _ in range(12):
        paras = [wrap(s, width, LAST_PX) for s in S.LAST_LINES]
        hs = [block_h(len(p), LAST_PX) for p in paras]
        top = MAP_BOTTOM - 8 - sum(hs) - 12 * (len(paras) - 1)
        fw = free_width(top - 4, MAP_BOTTOM, bv.MARKER_X)
        if fw >= width - 0.5:
            break
        width = fw
    L.last_paras, L.last_heights, L.last_top, L.last_width = paras, hs, top, width
    L.last_tops = [top + sum(hs[:i]) + 12 * i for i in range(len(paras))]
    assert len(paras) == 3 and L.last_top >= L.fade_bottom + 20 and L.last_tops[-1] + hs[-1] <= MAP_BOTTOM - 8 + 0.01, \
        ("the three last-hold lines do not fit in the markers' area", L.last_top, L.fade_bottom)
    # the names block of the close views: bottom left of the map box, a white ground; its width the widest name
    roads = {s[1] for s in G.names_seq}
    places = {s[2] for s in G.names_seq}
    L.nb_w = max(max(text_w(s, NAME_ROAD_PX, "bold") for s in roads), max(text_w(s, NAME_PLACE_PX) for s in places)) + 28
    L.nb_h = block_h(1, NAME_ROAD_PX) + block_h(1, NAME_PLACE_PX) + 6 + 22
    L.nb_x0, L.nb_y1 = 16, MAP_BOTTOM - 12
    L.nb_y0 = L.nb_y1 - L.nb_h
    # the fuel segment's rows: the posted markers' size (30 px) reduced by 0.5 px until the longest row fits the free width
    # of the marker rows, never under 22 px (the posted rule)
    L.seg_sw = 18
    fw = free_width(bv.MARKER_Y0 - 6, bv.MARKER_Y0 + 2 * bv.MARKER_PITCH + 44, bv.MARKER_X)
    px_ = float(bv.MARKER_PX)
    while max(text_w(seg_row_text(q), px_) for q in ("bev", "hybrid", "other")) + L.seg_sw + 10 > fw - 4 and px_ > 22:
        px_ -= 0.5
    assert max(text_w(seg_row_text(q), px_) for q in ("bev", "hybrid", "other")) + L.seg_sw + 10 <= fw - 4, "the segment rows do not fit"
    L.seg_px, L.seg_free = px_, fw
    if FR:
        L.fut_labels = strip_label_layout()
    G.lay = L
    return L


# ------------------------------------------------------------------ builder VF: the strip's two future labels in French
STRIP_X0, STRIP_X1, STRIP_TOP, STRIP_BOTTOM = 112.0, W - 30.0, 900.0, 1012.0   # the posted strip's axes (draw_frame: [112, 1012 - 112, W - 142, 112] px)
FUT_LABEL_PX, FUT_LABEL_LS = 15, 1.2       # the English labels' size; line spacing of a label set on two lines (matplotlib's default)
FUT_LABEL_RIGHT = STRIP_X1 - 4             # right-aligned 4 px inside the strip's right edge
FUT_LABEL_CLEAR = 10                       # px between a label and every curve vertex under it (the moving marker's disc is about 7.5 px in radius)
FUT_LABEL_SIDE = 12                        # px beside a label in which the vertices count too (the marker's disc and the check's 4 px)
FUT_LABEL_GAP = 6                          # px between the two labels


def _label_h(lines):
    f, r = probe()
    t = f.text(0, 0, "\n".join(lines), fontsize=FUT_LABEL_PX * 72 / DPI, linespacing=FUT_LABEL_LS, va="top", ha="right", multialignment="right")
    e = t.get_window_extent(r)
    t.remove()
    return e.height, e.width


def strip_label_layout():
    """French: the English places the two labels 30 px right of the strip's legend, on its first two rows; the French
    legend's second line is 619 px against 463, and there the labels (566 and 469 px) would run over the past curve when
    the strip is widened to 2068 (room about 527 and 371 px). They are MOVED, words unchanged, beside the future lines:
    right-aligned at the strip's right edge, the first from the top of the axis (the English labels' top, 0.97), the
    second under it; each on the fewest lines (greedy breaks, plain spaces only) for which the whole block, at the
    strip's full width (to 2068), lies FUT_LABEL_CLEAR px or more above every vertex of the three curves within
    FUT_LABEL_SIDE px of it (the curves fall to the right, so the lines sit in the empty upper right corner).
    Returns [(text, colour, lines, x right px, y top px, width px, height px)]."""
    xmax = END_YEAR + 2.0
    X = STRIP_X0 + (np.r_[G.c.yrs, G.fut_years[1:], G.fut_years[1:]] - 1897.0) / (xmax - 1897.0) * (STRIP_X1 - STRIP_X0)
    Y = STRIP_BOTTOM - np.r_[G.c.vals, G.fut_vals[1:], G.l5_vals[1:]] / R1.STRIP_YMAX * (STRIP_BOTTOM - STRIP_TOP)
    top = STRIP_TOP + 0.03 * (STRIP_BOTTOM - STRIP_TOP)
    out = []
    for txt, col in ((S.STRIP_FUTURE, "#555555"), (S.STRIP_LATEST5, "#8a8a8a")):
        got = None
        for n in (1, 2, 3):
            lines0 = ["Ag"] * n
            h, _ = _label_h(lines0)
            bad = Y < top + h + FUT_LABEL_CLEAR
            x_left = float(X[bad].max()) + FUT_LABEL_SIDE + 1 if bad.any() else STRIP_X0
            width = FUT_LABEL_RIGHT - x_left
            if width <= 0 or len(wrap(txt, width, FUT_LABEL_PX)) > n:
                continue
            lines = wrap(txt, width, FUT_LABEL_PX)        # greedy: the first label breaks after its comma (« … 40 ans, / sans ajout … »)
            h, w_ = _label_h(lines)
            assert len(lines) == n and w_ <= width + 0.01 and not (Y[(X >= FUT_LABEL_RIGHT - w_ - FUT_LABEL_SIDE)] < top + h + FUT_LABEL_CLEAR).any()
            got = (txt, col, lines, FUT_LABEL_RIGHT, top, w_, h)
            break
        assert got is not None, ("no placement for the strip label beside the future lines", txt)
        out.append(got)
        top = top + got[6] + FUT_LABEL_GAP
    assert out[-1][4] + out[-1][6] <= STRIP_BOTTOM - 4, "the strip labels reach the axis"
    return out


def seg_row_text(q):
    return S.SEG_ROW.format(label=S.LEGEND[q], n=NUM(G.seg_n[q]), pct=DEC1(G.seg_pct[q]))


# ------------------------------------------------------------------ the overlays (added just before saving) and their checks
def add_text(fig, mine, x, y, s, px, alpha, **kw):
    kw.setdefault("color", INK); kw.setdefault("va", "top"); kw.setdefault("ha", "left")
    t = fig.text(x / W, 1 - y / H, s, fontsize=px * 72 / DPI, alpha=alpha, zorder=21, linespacing=1.3, **kw)
    mine.append(t)
    return t


def overlay_for(r, rec):
    """The callable run by EnhFig.savefig for frame r; rec receives what was drawn and checked."""
    L = layout()

    def hook(fig):
        ax, sax = fig.axes[0], fig.axes[1]
        xlim, ylim = ax.get_xlim(), ax.get_ylim()
        m = (xlim[1] - xlim[0]) / bv.MAP["width"]
        mine, mine_map, strip_texts = [], [], []
        boxes = []
        wide = r.kind in ("wide", "fade", "fuel") or (r.kind == "tail" and r.width_m >= G.w_full - 1e-6)
        # ---- the road followed, legs 2-5 (the posted code draws the A-15 itself, in the run-time colour)
        if r.kind == "tail" and r.map_a > 0.004:
            ax.add_collection(LineCollection(G.city_lines, colors=DARK, linewidths=2.6, alpha=0.85 * r.map_a, zorder=2.5, capstyle="round"))
        # ---- the « A-15 » label (the posted rule: right-aligned 9 px left of its anchor), at the owner's place
        if r.a15_label_a > 0.004:
            u = float(r.a15_transition_u)                  # section 22: at the owner's place throughout; only the colour changes (1964-1978)
            q = G.a15_anchor
            if xlim[0] < q[0] < xlim[1] and ylim[0] < q[1] < ylim[1]:
                ta = ax.text(q[0] - 9 * m, q[1], S.A15, fontsize=16 * 72 / DPI, color=a15_colour(u), va="center", ha="right", weight="bold", zorder=7,
                             alpha=r.a15_label_a, clip_on=True,
                             path_effects=[patheffects.withStroke(linewidth=3, foreground="white", alpha=r.a15_label_a)])
                mine_map.append(ta)
        # ---- street names of set B (set A is drawn by the posted code through _g["names"])
        if r.kind == "tail" and r.names_a_B > 0.01:
            bar = A.nice_bar(xlim[1] - xlim[0])
            hpx = bv.MAP["height"]
            bar_box = shapely.box(xlim[0] + (1880 - bar / m - 14) * m, ylim[1] - (hpx - 16) * m, xlim[0] + 1894 * m, ylim[1] - (hpx - 66) * m)
            U.draw_names(ax, G.namesB, alpha=r.names_a_B, avoid=[bar_box], m=m)
        # ---- legend block (top left of the map box)
        if r.legend_a > 0.001:
            la = r.legend_a
            for i, k in enumerate(CLS):
                yc = L.swatch_y[i]
                fig.add_artist(Ellipse(((LEG_X + LEG_SW / 2) / W, 1 - yc / H), LEG_SW / W, LEG_SW / H, transform=fig.transFigure,
                                       facecolor=COLOURS[k], edgecolor="none", zorder=20, alpha=la))
                add_text(fig, mine, L.leg_label_x, yc, S.LEGEND[k], LEG_PX, la, va="center")
            if r.kind in ("wide", "tail", "fuel"):
                if r.fuel_a > 0.001:
                    add_text(fig, mine, LEG_X, L.fuel_y, "\n".join(L.fuel_lines[r.fuel_text]), FUEL_PX, r.fuel_a, color=GREY)
            else:
                add_text(fig, mine, LEG_X, L.fixed_y, "\n".join(L.fixed_lines), FIXED_PX, r.fixed_line_a, color=INK)
            if r.legend_box_a > 0.004:
                fig.canvas.draw()
                ext = [t.get_window_extent(fig.canvas.get_renderer()) for t in mine]
                box = (LEG_X - 10, LEG_Y - 6, max(e.x1 for e in ext) + 12, max(H - e.y0 for e in ext) + 8)
                fig.add_artist(Rectangle((box[0] / W, 1 - box[3] / H), (box[2] - box[0]) / W, (box[3] - box[1]) / H, transform=fig.transFigure,
                                         facecolor="white", edgecolor="#bbbbbb", linewidth=0.6, alpha=r.legend_box_a, zorder=19))
                boxes.append(("legend box", box))
        # ---- notes of the markers' area
        if r.onset_line_a > 0.001:
            lines, w_, top, bot = L.onset
            add_text(fig, mine, bv.MARKER_X, top, "\n".join(lines), NOTE_PX, r.onset_line_a, color=MARK_INK)
        if r.opening_line_a > 0.001:
            lines, w_, top, bot = L.opening
            add_text(fig, mine, bv.MARKER_X, top, "\n".join(lines), NOTE_PX, r.opening_line_a, color=MARK_INK)
        if r.kind == "fade" and r.part != "fade-out opening hold":
            act = milestones_at(r.data_time)
            if act:
                add_text(fig, mine, bv.MARKER_X, L.ms_head_y, S.MILESTONES_HEAD, MS_NOTE_PX, max(a for _, a, _ in act), color=GREY, style="italic")
            for i, a, newer in act:
                it = L.ms_items[i]
                y = L.ms_top + sum(push * (L.ms_items[j]["tot"] + L.ms_gap) for j, push in newer)
                for dy, lines in it["rows"]:
                    add_text(fig, mine, bv.MARKER_X, y + dy, str(S.MILESTONES[i][0]), MS_PX, a, color=MARK_INK, weight="bold")
                    add_text(fig, mine, L.ms_text_x, y + dy, "\n".join(lines), MS_PX, a, color=MARK_INK)
                if it["note"]:
                    add_text(fig, mine, L.ms_text_x, y + it["h"] + 4, "\n".join(it["note"]), MS_NOTE_PX, a, color=GREY)
        if r.last_lines_a > 0.001:
            last_texts = [add_text(fig, mine, bv.MARKER_X, y, "\n".join(para), LAST_PX, r.last_lines_a, color=MARK_INK)
                          for para, y in zip(L.last_paras, L.last_tops)]
            rec["_last_texts"] = last_texts
        # ---- the fuel segment: the rows that build up in the markers' area, and the strip left as at the end of 2025
        if r.kind == "fuel":
            for i, q in enumerate(("bev", "hybrid", "other")):
                a_ = float(r[f"row_{q}_a"])
                if a_ > 0.001:
                    px_ = L.seg_px
                    y = bv.MARKER_Y0 + i * bv.MARKER_PITCH + (bv.MARKER_PX - px_) * 0.5
                    yc = y + px_ * 0.62
                    fig.add_artist(Ellipse(((bv.MARKER_X + L.seg_sw / 2) / W, 1 - yc / H), L.seg_sw / W, L.seg_sw / H, transform=fig.transFigure,
                                           facecolor=COLOURS[q], edgecolor="none", zorder=20, alpha=a_))
                    add_text(fig, mine, bv.MARKER_X + L.seg_sw + 10, y, seg_row_text(q), px_, a_, color=MARK_INK)
            n25 = float(TOTAL_2025)
            for ln in sax.lines:
                xd = np.asarray(ln.get_xdata(), dtype=float)
                if len(xd) == 2 and xd[0] == xd[1] == 2025.0:
                    ln.set_ydata([0, n25])
                elif len(xd) == 1 and xd[0] == 2025.0 and ln.get_marker() == "o":
                    ln.set_ydata([n25])
        # ---- names along the path (close views)
        if r.names_block_a > 0.001:
            blk, roads, places = name_state(int(r.plan_frame))
            fig.add_artist(Rectangle((L.nb_x0 / W, 1 - L.nb_y1 / H), L.nb_w / W, L.nb_h / H, transform=fig.transFigure,
                                     facecolor="white", edgecolor="#bbbbbb", linewidth=0.6, alpha=BOX_ALPHA * blk, zorder=19))
            boxes.append(("names box", (L.nb_x0, L.nb_y0, L.nb_x0 + L.nb_w, L.nb_y1)))
            for v, a in roads:
                add_text(fig, mine, L.nb_x0 + 14, L.nb_y0 + 11, v, NAME_ROAD_PX, blk * a, weight="bold", gid="xfade:road")
            for v, a in places:
                add_text(fig, mine, L.nb_x0 + 14, L.nb_y0 + 11 + block_h(1, NAME_ROAD_PX) + 6, v, NAME_PLACE_PX, blk * a, color=MARK_INK, gid="xfade:place")
        # ---- the strip of the fade-out: widened axis, the future lines and their labels
        if r.kind == "fade":
            xmax = float(r.strip_xmax)
            sax.set_xlim(1897, xmax)
            sax.set_xticks([x for x in range(1900, 2061, 10) if x <= xmax - 1])          # ticks to 2060 (section 20)
            ua = float(r.future_lines_a)
            if ua > 0.001:
                sax.add_collection(LineCollection([list(zip(G.fut_years, G.l5_vals))], colors="#a8a8a8", linewidths=1.3,
                                                  linestyles=(0, (1.2, 2.2)), zorder=2, alpha=ua))
                sax.add_collection(LineCollection([list(zip(G.fut_years, G.fut_vals))], colors="#555555", linewidths=1.8,
                                                  linestyles=(0, (1.2, 2.2)), zorder=3, alpha=ua))
                fig.canvas.draw()
                firstcol = [t for t in sax.texts if t.get_text() in [q[0] for q in R1.LEGEND]]
                assert len(firstcol) == 3
                if FR:      # builder VF: beside the future lines, at the strip's full width only (strip_label_layout)
                    la_ = float(r.future_labels_a)
                    if la_ > 0.001:
                        assert sax.get_xlim() == (1897.0, END_YEAR + 2.0), ("French strip labels on a strip not fully widened", int(r.frame))
                        inv = sax.transData.inverted()
                        for txt, col, lines, xr, yt, w_, h_ in L.fut_labels:
                            xd_, yd_ = inv.transform((xr, H - yt))
                            strip_texts.append(sax.text(xd_, yd_, "\n".join(lines), fontsize=FUT_LABEL_PX * 72 / DPI, color=col, va="top", ha="right",
                                                        multialignment="right", linespacing=FUT_LABEL_LS, alpha=la_))
                else:
                    x1 = max(t.get_window_extent(fig.canvas.get_renderer()).x1 for t in firstcol) + 30
                    xd = sax.transData.inverted().transform((x1, 0))[0]
                    for i, (txt, col) in enumerate([(S.STRIP_FUTURE, "#555555"), (S.STRIP_LATEST5, "#8a8a8a")]):
                        strip_texts.append(sax.text(xd, R1.STRIP_YMAX * (0.97 - 0.21 * i), txt, fontsize=15 * 72 / DPI, color=col, va="top", alpha=ua))
        panel_texts, bar_checks = [], {}
        if float(r.strip_a) < 1.0:
            fade_axes(sax, float(r.strip_a), float(r.strip_text_a))
        if float(r.panel_a) > 0.0:
            panel_texts, bar_checks = draw_bar_panel(fig, r)
        rec.update(check_overlays(fig, r, mine, mine_map, strip_texts, boxes, wide, panel_texts=panel_texts))
        if "_last_texts" in rec:          # section 28: the three last-hold lines, their boxes as drawn, apart and stacked in order
            rr_ = fig.canvas.get_renderer()
            ex_ = [t.get_window_extent(rr_) for t in rec.pop("_last_texts")]
            assert len(ex_) == 3 and all(H - ex_[i].y0 <= H - ex_[i + 1].y1 for i in range(2)) and H - ex_[0].y1 >= L.fade_bottom + 20, \
                ("the last-hold lines overlap or reach the fixed line", int(r.frame))
            rec["last_hold_boxes_px"] = " ; ".join(f"({e.x0:.0f}, {H - e.y1:.0f})-({e.x1:.0f}, {H - e.y0:.0f})" for e in ex_)
        rec.update(bar_checks)
        rec["panel_boxes"] = [(n_, tuple(round(float(v), 1) for v in b_)) for n_, b_ in boxes]

    return hook


def check_overlays(fig, r, mine, mine_map, strip_texts, boxes, wide, panel_texts=()):
    """This video's checks of its own additions (the posted frame's checks ran before, in draw_frame)."""
    fig.canvas.draw()
    rr = fig.canvas.get_renderer()
    ax, sax = fig.axes[0], fig.axes[1]
    ext = lambda t: t.get_window_extent(rr)
    vis = lambda t: t.get_visible() and t.get_text().strip() and (t.get_alpha() is None or t.get_alpha() > 0.02)
    allt = [t for t in fig.findobj(matplotlib.text.Text) if vis(t) and t.get_gid() != "mapname"]
    assert not any(S.LIFE_LINE_OLD in t.get_text() for t in fig.findobj(matplotlib.text.Text)), ("the withdrawn 1950 life-table line is drawn", int(r.frame))
    for t in allt:
        e = ext(t)
        assert e.x0 >= -0.5 and e.x1 <= W + 0.5 and e.y0 >= -0.5 and e.y1 <= H + 0.5, ("a text leaves the frame", r.frame, t.get_text()[:30])
        assert t.get_fontsize() * DPI / 72 >= 15 - 1e-6, ("a text under 15 px", r.frame, t.get_text()[:30])
    mineset = [t for t in mine + mine_map + strip_texts + list(panel_texts) if vis(t)]
    pairs = 0                  # no exemption: in the cross-fades the strip's and the panel's texts are never shown together
    for t in mineset:
        e = ext(t)
        for o in allt:
            if o is t:
                continue
            f_ = ext(o)
            if f_.width == 0:
                continue
            pairs += 1
            assert e.x1 + 4 <= f_.x0 or f_.x1 + 4 <= e.x0 or e.y1 <= f_.y0 or f_.y1 <= e.y0, \
                ("texts overlap", int(r.frame), t.get_text()[:40], o.get_text()[:40], (e.x0, H - e.y1, e.x1, H - e.y0), (f_.x0, H - f_.y1, f_.x1, H - f_.y0))
    sbox = sax.get_window_extent(rr)
    for t in mine:
        if not vis(t):
            continue
        e = ext(t)
        top, bot = H - e.y1, H - e.y0
        assert top >= MAP_TOP - 0.5 and bot <= MAP_BOTTOM + 0.5, ("an added text leaves the map box (or reaches the strip)", int(r.frame), t.get_text()[:40], top, bot)
        assert e.y0 >= sbox.y1 - 0.5 or e.x1 <= sbox.x0 or e.x0 >= sbox.x1, ("an added text on the strip", int(r.frame), t.get_text()[:30])
        if wide:
            bx = shapely.box(e.x0, top, e.x1, bot)
            assert not bx.intersects(G.opx), ("an added text covers the territory", int(r.frame), t.get_text()[:40], bx.bounds)
    # the strip's new labels: clear of every curve, inside the strip
    if strip_texts:
        cx = np.r_[G.c.yrs, G.fut_years[1:], G.fut_years[1:]]
        cy = np.r_[G.c.vals, G.fut_vals[1:], G.l5_vals[1:]]
        cpx = sax.transData.transform(np.column_stack([cx, cy]))
        for t in strip_texts:
            e = ext(t)
            inside = (cpx[:, 0] >= e.x0 - 4) & (cpx[:, 0] <= e.x1 + 4)
            assert not inside.any() or cpx[inside, 1].max() < e.y0 - 2, ("a strip label on a curve", int(r.frame), t.get_text()[:30])
            assert e.x1 <= sbox.x1 + 0.5, ("a strip label leaves the strip", int(r.frame))
        if FR:      # builder VF: each label where strip_label_layout put it, inside the strip, clear of the moving marker's disc
            L_ = layout()
            mk_ = [ln for ln in sax.lines if ln.get_marker() == "o"]
            assert len(strip_texts) == 2 and len(mk_) == 1
            em = mk_[0].get_window_extent(rr)
            for t, (_, _, lines, xr, yt, w_, h_) in zip(strip_texts, L_.fut_labels):
                e = ext(t)
                assert abs(e.x1 - xr) < 0.6 and abs((H - e.y1) - yt) < 0.6 and abs(e.width - w_) < 0.6 and abs(e.height - h_) < 0.6 \
                    and t.get_text() == "\n".join(lines) and e.y0 >= sbox.y0 + 4 and H - e.y1 >= H - sbox.y1 - 0.5, \
                    ("a French strip label off its planned place", int(r.frame), t.get_text()[:30], (e.x0, H - e.y1, e.x1, H - e.y0))
                assert em.x1 + 2 <= e.x0 or e.x1 + 2 <= em.x0 or em.y1 + 2 <= e.y0 or e.y1 + 2 <= em.y0, \
                    ("a French strip label on the strip's marker", int(r.frame), t.get_text()[:30])
    if FR:      # builder VF: every text of the frame in French (map labels from OpenStreetMap aside)
        fr_text_check([t.get_text() for t in fig.findobj(matplotlib.text.Text) if t.get_text().strip() and t.get_gid() != "mapname"], int(r.frame))
    # the boxes (legend ground, names block) do not cover the scale bar or one another
    bar = A.nice_bar(ax.get_xlim()[1] - ax.get_xlim()[0])
    m = (ax.get_xlim()[1] - ax.get_xlim()[0]) / bv.MAP["width"]
    bar_px = (1880 - bar / m - 14, MAP_TOP + bv.MAP["height"] - 66, 1894, MAP_TOP + bv.MAP["height"] - 16)
    for name, b in boxes:
        assert shapely.box(*b).disjoint(shapely.box(*bar_px)), (name, "covers the scale bar", int(r.frame))
    if len(boxes) == 2:
        assert shapely.box(*boxes[0][1]).disjoint(shapely.box(*boxes[1][1])), ("the two boxes overlap", int(r.frame))
    out = dict(texts_added=len(mineset), text_pairs_checked=pairs)
    a15 = [t for t in mine_map if t.get_text() == S.A15]
    if a15:
        e = ext(a15[0])
        out["a15_label_box_px"] = tuple(round(float(v), 1) for v in (e.x0, H - e.y1, e.x1, H - e.y0))
    return out


# ------------------------------------------------------------------ drawing a frame
def draw(r, out, half=False):
    """Draw frame r (a row of the frame plan) to out. Returns the record of what was drawn."""
    c = G.c
    rec = dict(frame=int(r.frame), part=r.part)
    EnhFig.half = half
    t0 = time.time()
    if r.kind in ("wide", "fade", "fuel"):
        layer, ndrawn, cnt, npulse = layer_fuel(r) if r.kind == "fuel" else layer_wide(r)
        if float(r.panel_a) > 0:
            if r.fuel_phase == "clear":        # the dots being cleared are the end-of-2025 map; no class has been added back: no bar
                assert [int(r.bar_bev), int(r.bar_hybrid), int(r.bar_other)] == [0, 0, 0], ("a bar during the clear", r.frame)
            else:
                assert [int(r.bar_bev), int(r.bar_hybrid), int(r.bar_other)] == [int(cnt[2]), int(cnt[1]), int(cnt[0])], \
                    ("a bar's value differs from its class's dots drawn", r.frame, cnt)
            rec.update(bar_values_eq_dots="clear: no bar" if r.fuel_phase == "clear" else "yes")
        if r.kind == "fuel":
            assert ndrawn == int(r.number_shown), (r.frame, ndrawn, r.number_shown)
            if r.fuel_phase != "clear":
                assert [int(cnt[2]), int(cnt[1]), int(cnt[0])] == [int(r.fuel_bev), int(r.fuel_hybrid), int(r.fuel_other)], (r.frame, cnt)
        rec.update(dots_drawn=ndrawn, other=int(cnt[0]), hybrid=int(cnt[1]), bev=int(cnt[2]), onset_highlighted_dots=npulse)
        if r.kind == "fade":
            assert ndrawn == int(r.number_shown), (r.frame, ndrawn, r.number_shown)
            gone = G.alive25 & (G.gone_k <= int(r.fade_k))
            assert not (G.alive25 & ~gone & (G.tleave <= r.data_time + 1e-9)).any()
        bv._g.update(out_parts=[], out_labels=[], names=[], a15_labels=[])
        y = int(r.year_shown)
        if r.kind == "fade":
            markers = [(a_, b_, al * float(r.posted_marker_fade), s_) for a_, b_, al, s_ in bv.markers_at(2026.0)] if r.posted_markers else []
            old_cap, old_st = bv.CAPTION, bv._g["status"].get(y)
            bv.CAPTION = S.FADE_CAPTION
            bv._g["status"][y] = (S.FADE_STATUS, GREY, "d", "model")        # an empty text: the status line is dropped
        elif r.kind == "fuel":
            markers = [(a_, b_, al * float(r.posted_marker_fade), s_) for a_, b_, al, s_ in bv.markers_at(2026.0)
                       if al * float(r.posted_marker_fade) > 0.02]
            old_cap = bv.CAPTION
            bv.CAPTION = r.segment_caption if r.segment_caption else R1.CAPTION
        else:
            markers = bv.markers_at(r.data_time)
        EnhFig.overlay = overlay_for(r, rec)
        bv.A15_COLOUR = a15_colour(float(r.a15_transition_u))               # the line's colour (run time; DARK after 1978)
        try:
            bv.draw_frame(y, int(r.number_shown), r.data_time - 1, G.xl, G.yl, layer, out, 1.0, 0.0,
                          f"the view is {(G.xl[1]-G.xl[0])/1000:.0f} km wide", R1.CREDIT, markers=markers, half=False)
        finally:
            EnhFig.overlay = None
            bv.A15_COLOUR = DARK
            if r.kind == "fuel":
                bv.CAPTION = old_cap
                assert bv.CAPTION == R1.CAPTION
            if r.kind == "fade":
                bv.CAPTION = old_cap
                if old_st is None:
                    del bv._g["status"][y]
                else:
                    bv._g["status"][y] = old_st
                assert bv._g["status"] == G.status_posted and bv.CAPTION == R1.CAPTION
    elif r.kind == "tail":
        load_map()
        p = int(r.plan_frame)
        cx, cy, w = G.cam[p]
        xlim, ylim = bv.view_of((cx, cy), w)
        covers = [A.dot_cover(c, G.alive25 & (G.cls25 == q), xlim, ylim, float(r.dot_radius_px)) for q in range(3)]
        layer = SC.colour_layer(covers, float(r.dot_opacity))
        inview = G.alive25 & (c.dxy[:, 0] >= xlim[0]) & (c.dxy[:, 0] <= xlim[1]) & (c.dxy[:, 1] >= ylim[0]) & (c.dxy[:, 1] <= ylim[1])
        rec.update(dots_in_view=int(inview.sum()))
        if float(r.panel_a) > 0:
            cnt_ = np.bincount(G.cls25[G.alive25], minlength=3)
            assert [int(r.bar_bev), int(r.bar_hybrid), int(r.bar_other)] == [int(cnt_[2]), int(cnt_[1]), int(cnt_[0])]
            rec.update(bar_values_eq_dots="yes")
        narrow = w < G.w_full - 1e-6
        bv._g.update(osm=G.osm, out_parts=G.out_parts, out_labels=G.out_labels, names=G.namesA, a15_labels=[],
                     lw=0.60 * 17 * OUTSIDE_LABEL_CHARS * (bv.WF / bv.MAP["width"]), lh=1.7 * 17 * (bv.WF / bv.MAP["width"]))
        wt = f"{w/1000:.0f}" if w >= 20_000 else f"{w/1000:.1f}".rstrip("0").rstrip(".")
        EnhFig.overlay = overlay_for(r, rec)
        try:
            bv.draw_frame(2025, int(r.number_shown), 2025, xlim, ylim, layer, out, 0.0 if narrow else 1.0, float(r.map_a), f"the view is {wt} km wide",
                          R1.CREDIT_MAP if r.map_a > 0.004 else R1.CREDIT, markers=(), half=False,
                          names_a=float(r.names_a_A), bld_a=float(r.buildings_a))
        finally:
            EnhFig.overlay = None
    elif r.kind == "card":
        closing_frame(int(r.frame) - CLOSE0, out, half)
    elif r.kind == "card2":
        card2_frame(r, out, half)
    else:
        raise ValueError(r.kind)
    rec["seconds_to_draw"] = round(time.time() - t0, 2)
    return rec


_CARD2 = {}


CARD2_X, CARD2_W, CARD2_TITLE_W = 190, W - 380, W - 190 - 60     # section 25's layout: left block at x 190, 1,540 px wide;
#                                                                     the title alone may run to 60 px from the right edge
CARD2_TITLE_PX, CARD2_TEXT_PX, CARD2_GAP = 82, 44, 54             # section 25's sizes (the opening card's): title 82 px bold,
#                                                                     text 44 px; gap 54 px (section 25's title-to-text gap)
CARD2_MARGIN = 20                                                 # the posted cards' assert: every text 20 px or more from the edges
CARD2_TEXT_FR_SHA256 = "06b1fae0305e27e46eed43eaffff046355691ea902cc595ab1cae3a9f6826f1e"   # builder VF: the ruled French paragraph (section 36)
CARD2_TITLE_PX_FR = 68                                            # builder VF2: the French title's size, protocol section 38 (the owner:
#                                                                     « Yes to both questions »): two lines, both within the paragraph's
#                                                                     1,540 px (builder VF's 74 px let the second line run past it)


def card2_protocol_texts():
    """The card's title and text as written in the protocol, section 32 (« Title: « … » », « Text: « … » »)."""
    p = (REGION / "PROTOCOL_region_video_enhanced.md").read_text(encoding="utf-8")
    sec = p.split("\n## 32. ", 1)[1].split("\n## ", 1)[0]
    return re.search(r"^Title: « (.+) »$", sec, re.M).group(1), re.search(r"^Text: « (.+) »$", sec, re.M).group(1)


def card2_runs(s):
    """CARD2_TEXT -> [(run, italic)]: *…* marks the italic words (the asterisks are never drawn)."""
    parts = re.split(r"\*([^*]+)\*", s)
    runs = [(p, i % 2 == 1) for i, p in enumerate(parts) if p]
    assert "*" not in "".join(p for p, _ in runs), "an unpaired asterisk in CARD2_TEXT"
    return runs


def _card2_fonts(r, px):
    fn, fi = (r._prepare_font(FontProperties(size=px * 72 / DPI, style=st)) for st in ("normal", "italic"))
    return fn, fi


def _pen(font, s):
    """matplotlib's own layout of s (as the Agg renderer draws it): {character index where a glyph cluster starts: pen x},
    and the advance of the whole string (the pen x of a « | » set after it)."""
    pos, k = {}, 0
    for it in font._layout(s + "|", flags=get_hinting_flag()):
        pos[k] = float(it.x)
        k += len(it.char)
    assert k == len(s) + 1
    return pos, pos[len(s)]


def _slot(px, weight="normal"):
    """The line slot of linespacing 1.3, as matplotlib 3.11 sizes it (Text._get_layout: 1.3 x the font's OS/2 typo ascender
    plus descender), and the baseline's place in it (the typo box centred in the slot): (slot height, baseline below the
    slot's top). Every line of the card gets the SAME slot, so the baselines are evenly spaced (builder V4: matplotlib's
    own multi-line layout centres each line's INK in its slot, so a line without descenders moves the baselines around it,
    by up to about 9 px here)."""
    from matplotlib.font_manager import get_font, fontManager
    font = get_font(fontManager._find_fonts_by_props(FontProperties(size=px * 72 / DPI, weight=weight)))
    t = font.get_sfnt_table("OS/2")
    sc = px / font.get_sfnt_table("head")["unitsPerEm"]
    a, d = t["sTypoAscender"] * sc, -t["sTypoDescender"] * sc
    slot = 1.3 * (a + d)
    return slot, (slot - (a + d)) / 2 + a


def _card2_draw(fig, r, title_lines, title_y, lines, text_y, ital, mode="runs", italic=True):
    """Draws the card on fig: the title's lines (bold) from title_y and the paragraph's lines from text_y (pixels from the
    top), one slot of linespacing 1.3 a line (_slot), each line on its own baseline. mode « lines »: each paragraph line
    as one text in the normal face; mode « runs »: each line as runs at the pen positions of the line set in the normal
    face (matplotlib's own layout, as the Agg renderer draws it), with italic=True the runs flagged in ital (one boolean per
    character of the plain text) in the italic face of the same family. Returns (title artists, [(artist, italic)],
    title baselines, paragraph baselines), baselines in pixels from the top."""
    ts, tb0 = _slot(CARD2_TITLE_PX, "bold")
    ps, pb0 = _slot(CARD2_TEXT_PX)
    tbase = [title_y + tb0 + k * ts for k in range(len(title_lines))]
    pbase = [text_y + pb0 + k * ps for k in range(len(lines))]
    tarts = [fig.text(CARD2_X / W, 1 - y / H, ln, fontsize=CARD2_TITLE_PX * 72 / DPI, weight="bold", color=INK, va="baseline", ha="left")
             for ln, y in zip(title_lines, tbase)]
    fz = CARD2_TEXT_PX * 72 / DPI
    fn, _ = _card2_fonts(r, CARD2_TEXT_PX)
    arts, o = [], 0
    for line, y in zip(lines, pbase):
        if mode == "lines":
            arts.append((fig.text(CARD2_X / W, 1 - y / H, line, fontsize=fz, color=INK, va="baseline", ha="left"), False))
        else:
            pen, _ = _pen(fn, line)
            fl = ital[o:o + len(line)]
            k = 0
            while k < len(line):
                j = k
                while j < len(line) and fl[j] == fl[k]:
                    j += 1
                assert k in pen, ("a run starts inside a glyph cluster", line, k)
                it = bool(fl[k]) and italic
                arts.append((fig.text((CARD2_X + pen[k]) / W, 1 - y / H, line[k:j], fontsize=fz, style="italic" if it else "normal",
                                      color=INK, va="baseline", ha="left"), it))
                k = j
        o += len(line) + 1                     # the wrap's break was one plain space
    return tarts, arts, tbase, pbase


def _card2_render(title_lines, title_y, lines, text_y, ital, mode="runs", italic=True):
    fig = _plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
    fig.patch.set_alpha(0.0)
    r = fig.canvas.get_renderer()
    tarts, arts, tbase, pbase = _card2_draw(fig, r, title_lines, title_y, lines, text_y, ital, mode=mode, italic=italic)
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba()).astype(np.float32) / 255.0
    eb = lambda a: (lambda e: (e.x0, H - e.y1, e.x1, H - e.y0))(a.get_window_extent(r))
    info = dict(title=[eb(a) for a in tarts], runs=[(eb(a), it, a.get_text(), a.get_style()) for a, it in arts], tbase=tbase, pbase=pbase)
    _plt.close(fig)
    return rgba, info


def _ink(alpha, rows=None):
    """Ink bounds (x0, y0, x1, y1, pixels, inclusive) of an alpha plane, optionally within rows (y0, y1)."""
    a = alpha if rows is None else np.where((np.arange(H)[:, None] >= rows[0]) & (np.arange(H)[:, None] <= rows[1]), alpha, 0)
    ys, xs = np.nonzero(a > 0)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def card2_layer():
    """The title card (protocol section 32; section 25's style): white, a title (82 px bold) and ONE paragraph (44 px,
    normal weight) with « total » in the italic face of the card's font, left block at x 190 (title to 60 px from the
    right edge, paragraph 1,540 px wide), centred vertically, title-to-text gap 54 px, one slot of linespacing 1.3 a line
    (evenly spaced baselines). The paragraph is wrapped on plain spaces only (the no-break space before each em dash
    keeps the dash off the start of a line), in the greedy wrap's number of lines with the breaks balanced
    (wrap_balanced: no word alone on the last line). Each line is drawn as runs at matplotlib's own pen positions;
    checked below, pixel for pixel, against the same lines drawn whole."""
    if "layer" in _CARD2:
        return _CARD2["layer"]
    runs = card2_runs(S.CARD2_TEXT)
    plain = "".join(p for p, _ in runs)
    ital = np.concatenate([np.full(len(p), it, dtype=bool) for p, it in runs])
    if FR:
        # ---- builder VF, French: the protocol's section 36 gives the title (and the points « diminution », « s'amenuiser »);
        # the paragraph, ruled « Agreed on all » as it stands in strings_enhanced_fr.py, is pinned by its SHA-256 as read
        # at the start of builder VF's work (commit 11977724); the same structure as the English
        global CARD2_TITLE_PX
        sec = (REGION / "PROTOCOL_region_video_enhanced.md").read_text(encoding="utf-8").split("\n## 36. ", 1)[1].split("\n## ", 1)[0]
        t36 = re.search(r"title « (.+?) »;", sec).group(1)
        nb = " "
        ok(getattr(S, "CARD2_BOLD", None) is None and _norm(S.CARD2_TITLE) == _norm(t36) and S.typo(S.CARD2_TITLE) == S.CARD2_TITLE
           and hashlib.sha256(S.CARD2_TEXT.encode("utf-8")).hexdigest() == CARD2_TEXT_FR_SHA256
           and [p for p, it in runs if it] == ["total"] and plain.count("—") == 2 and plain.count(nb + "— ") == 2
           and "diminution" in plain and "s'amenuiser" in plain and "'" in S.CARD2_TITLE and "’" not in S.CARD2_TITLE + plain
           and S.typo(plain) == plain,
           f"French: the title card's words: title « {S.CARD2_TITLE} » = the protocol's section 36 (a narrow no-break space before « ? »); one "
           f"paragraph of {len(plain.split())} words, the ruled text of strings_enhanced_fr.py (SHA-256 {CARD2_TEXT_FR_SHA256[:12]}…, with section "
           "36's « diminution » and « s'amenuiser »); « total » the only italic run; two em dashes, each with a no-break space (U+00A0) before it "
           "and a plain space after it (no line begins with a dash); straight apostrophes; the bold line (CARD2_BOLD) removed")
        fr_text_check([S.CARD2_TITLE, plain], "title card")
        # the title's size: the English 82 px gives three lines in French (« route ? » alone on the third). Builder VF set the
        # largest whole size at which it takes two lines within the English title's limit (74 px; its second line then ran
        # past the paragraph's width); builder VF2, protocol section 38 (the owner: « Yes to both questions »): 68 px, the
        # largest whole size at which it takes two lines within the paragraph's width (1,540 px)
        CARD2_TITLE_PX = CARD2_TITLE_PX_FR
        px_vf = next(px for px in range(82, 40, -1) if len(wrap(S.CARD2_TITLE, CARD2_TITLE_W, px, "bold")) <= 2)
        px_par = next(px for px in range(82, 40, -1) if len(wrap(S.CARD2_TITLE, CARD2_W, px, "bold")) <= 2)
        tl_t, tl_p = wrap(S.CARD2_TITLE, CARD2_TITLE_W, CARD2_TITLE_PX, "bold"), wrap(S.CARD2_TITLE, CARD2_W, CARD2_TITLE_PX, "bold")
        tw_ = [text_w(ln, CARD2_TITLE_PX, "bold") for ln in tl_t]
        ok(len(wrap(S.CARD2_TITLE, CARD2_TITLE_W, 82, "bold")) == 3 and CARD2_TITLE_PX == 68 == px_par and px_vf == 74
           and tl_t == tl_p and len(tl_t) == 2 and max(tw_) <= CARD2_W and len(wrap(S.CARD2_TITLE, CARD2_W, CARD2_TITLE_PX + 1, "bold")) == 3,
           f"French: the card's title takes {len(wrap(S.CARD2_TITLE, CARD2_TITLE_W, 82, 'bold'))} lines at 82 px bold "
           f"({' / '.join(wrap(S.CARD2_TITLE, CARD2_TITLE_W, 82, 'bold'))}); set at {CARD2_TITLE_PX} px bold (protocol section 38), the largest whole "
           f"size at which it takes two lines within the paragraph's width ({CARD2_W} px; at {CARD2_TITLE_PX + 1} px three lines); its lines "
           + " / ".join(f"« {ln} » {w_:.0f} px" for ln, w_ in zip(tl_t, tw_))
           + f", the same breaks within {CARD2_W} px as within the English title's limit ({CARD2_TITLE_W} px); builder VF's {px_vf} px (the largest "
           f"whole size taking two lines within {CARD2_TITLE_W} px) replaced; the paragraph stays at {CARD2_TEXT_PX} px")
    else:
        # ---- the words: the protocol's section 32, character for character
        pt, ptext = card2_protocol_texts()
        ok(getattr(S, "CARD2_BOLD", None) is None and S.CARD2_TITLE == pt and S.CARD2_TEXT.replace(S.NBSP, " ") == ptext
           and [p for p, it in runs if it] == ["total"] and plain.count("—") == 2 and plain.count(S.NBSP + "— ") == 2
           and "'" in S.CARD2_TITLE and "’" not in S.CARD2_TITLE + plain,
           f"the title card's words are the protocol's section 32 wording, character for character: title « {S.CARD2_TITLE} »; one paragraph of "
           f"{len(plain.split())} words; « total » the only italic run; two em dashes (U+2014), each with a no-break space before it and a plain "
           "space after it (typography: a line never begins with a dash); straight apostrophes as in the rest of the file; section 25's bold line "
           "(CARD2_BOLD) removed")
    # ---- the italic face: the same family's file flagged italic (DejaVu Sans names its slanted face « Oblique »)
    _p = _plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
    r0 = _p.canvas.get_renderer()
    fn, fi = _card2_fonts(r0, CARD2_TEXT_PX)
    fam = (fn.family_name, fn.style_name, Path(fn.fname).name, fi.family_name, fi.style_name, Path(fi.fname).name, str(fi.style_flags))
    pn, an = _pen(fn, "total")
    pi_, ai = _pen(fi, "total")
    _plt.close(_p)
    ok(fam[0] == fam[3] and fam[2] != fam[5] and "ITALIC" in fam[6] and Path(fi.fname).exists() and pn == pi_ and an == ai,
       f"the italic face: « {fam[3]} {fam[4]} » ({fam[5]}, style flags {fam[6]}), the italic member of the card's family « {fam[0]} {fam[1]} » "
       f"({fam[2]}); DejaVu Sans has no separately drawn italic, its italic style is this slanted face (the posted map's italic label uses it "
       f"too); « total » has the same pen positions and advance ({an:.1f} px at {CARD2_TEXT_PX} px) in both faces, so the italic changes no spacing")
    # ---- the breaks
    title_lines = wrap(S.CARD2_TITLE, CARD2_TITLE_W, CARD2_TITLE_PX, "bold")
    greedy = wrap(plain, CARD2_W, CARD2_TEXT_PX)
    lines = wrap_balanced(plain, CARD2_W, CARD2_TEXT_PX)
    ok(len(lines) == len(greedy) and len(lines[-1].split()) > 1,
       f"the paragraph's breaks: the greedy wrap at {CARD2_W} px gives {len(greedy)} lines, its last « {greedy[-1]} » "
       f"({len(greedy[-1].split())} word{'s' if len(greedy[-1].split()) > 1 else ''}); the card uses the same number of lines with the breaks "
       f"balanced (least sum of squared slack, all lines): last line « {lines[-1]} » ({len(lines[-1].split())} words)")
    ok(" ".join(lines) == plain and not any(ln.startswith("—") for ln in lines) and all(text_w(ln, CARD2_TEXT_PX) <= CARD2_W for ln in lines)
       and " ".join(title_lines) == S.CARD2_TITLE and all(text_w(ln, CARD2_TITLE_PX, "bold") <= CARD2_TITLE_W for ln in title_lines),
       f"the paragraph wraps within {CARD2_W} px into {len(lines)} lines at {CARD2_TEXT_PX} px (no line begins with a dash; line widths "
       + ", ".join(f"{text_w(ln, CARD2_TEXT_PX):.0f}" for ln in lines) + " px): " + " / ".join(f"« {ln} »" for ln in lines)
       + f"; the title wraps within {CARD2_TITLE_W} px into {len(title_lines)} lines at {CARD2_TITLE_PX} px bold (the greedy wrap, as section 25's "
       f"card; widths " + ", ".join(f"{text_w(ln, CARD2_TITLE_PX, 'bold'):.0f}" for ln in title_lines) + " px): "
       + " / ".join(f"« {ln} »" for ln in title_lines))
    # ---- the vertical layout: slots of linespacing 1.3, the block centred
    ts, _ = _slot(CARD2_TITLE_PX, "bold")
    ps, _ = _slot(CARD2_TEXT_PX)
    h_t, h_p = len(title_lines) * ts, len(lines) * ps
    ty = (H - (h_t + CARD2_GAP + h_p)) / 2
    py = ty + h_t + CARD2_GAP
    whole, _ = _card2_render(title_lines, ty, lines, py, ital, mode="lines")
    plainlayer, _ = _card2_render(title_lines, ty, lines, py, ital, mode="runs", italic=False)
    layer, bx = _card2_render(title_lines, ty, lines, py, ital, mode="runs", italic=True)
    # matplotlib's own one-block layout of the same lines (section 25's way), for the record: its baseline pitches
    _p = _plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
    r1 = _p.canvas.get_renderer()
    blk = _p.text(CARD2_X / W, 1 - py / H, "\n".join(lines), fontsize=CARD2_TEXT_PX * 72 / DPI, va="top", ha="left", linespacing=1.3)
    _, info_, _ = blk._get_layout(r1)
    _plt.close(_p)
    mpl_pitch = np.diff([-y_ for _, _, (_, y_) in info_])
    ok(np.allclose(np.diff(bx["pbase"]), ps) and np.allclose(np.diff(bx["tbase"]), ts) and abs(mpl_pitch.mean() - ps) < 2,
       f"evenly spaced lines: paragraph baselines every {ps:.2f} px (1.3 x the font's typo height at {CARD2_TEXT_PX} px), title baselines every "
       f"{ts:.2f} px; matplotlib's one-block layout of the same lines (section 25's way) would space them {mpl_pitch.min():.1f} to "
       f"{mpl_pitch.max():.1f} px (mean {mpl_pitch.mean():.2f}), by each line's ascenders and descenders")
    ok(np.array_equal(whole, plainlayer),
       "each paragraph line drawn as runs, every run in the normal face, is pixel-identical to the same line drawn whole (the run positions "
       "are matplotlib's own pen positions)")
    itb = [b for b, it, _, _ in bx["runs"] if it]
    pad = 3
    mask = np.zeros((H, W), dtype=bool)
    for b in itb:
        mask[max(0, int(np.floor(b[1])) - pad):int(np.ceil(b[3])) + pad + 1, max(0, int(np.floor(b[0])) - pad):int(np.ceil(b[2])) + pad + 1] = True
    dif = np.abs(layer - plainlayer).max(axis=2)
    ok(len(itb) == 1 and dif[~mask].max() == 0 and dif[mask].max() > 0.5
       and [(t, st) for _, it, t, st in bx["runs"] if it] == [("total", "italic")]
       and all(st == "normal" for _, it, _, st in bx["runs"] if not it),
       f"with « total » in the italic face, the card differs from the all-normal card only inside « total »'s box "
       f"{tuple(round(float(v), 1) for v in itb[0])} (+{pad} px; largest alpha difference inside {dif[mask].max():.2f}, outside 0): the italic shows")
    al = layer[..., 3]
    ink = _ink(al)
    ti = _ink(al, (0, int(py) - 1))
    pi2 = _ink(al, (int(py), H - 1))
    ok(ink[0] >= CARD2_X - 2 and ti[2] < CARD2_X + CARD2_TITLE_W and pi2[2] < CARD2_X + CARD2_W and ink[1] >= CARD2_MARGIN
       and ink[3] <= H - 1 - CARD2_MARGIN and len(title_lines) <= 2 and pi2[1] - ti[3] >= 40
       and (not FR or ti[2] < CARD2_X + CARD2_W),                      # builder VF2 (section 38): the French title within the paragraph's width
       (f"French (section 38): the title's ink ends at x {ti[2]}, within the paragraph's width (x {CARD2_X}-{CARD2_X + CARD2_W}); the paragraph's "
        f"own ink ends at x {pi2[2]}. " if FR else "") +
       f"the card's ink at 1920 x 1080: title {len(title_lines)} lines at {CARD2_TITLE_PX} px bold, x {ti[0]}-{ti[2]} (limit {CARD2_X}-"
       f"{CARD2_X + CARD2_TITLE_W}), y {ti[1]}-{ti[3]}; paragraph {len(lines)} lines at {CARD2_TEXT_PX} px, x {pi2[0]}-{pi2[2]} (limit {CARD2_X}-"
       f"{CARD2_X + CARD2_W}), y {pi2[1]}-{pi2[3]}; {pi2[1] - ti[3] - 1} px of white between them; margins top {ink[1]} px, bottom {H - 1 - ink[3]} px, "
       f"left {ink[0]} px, right {W - 1 - ink[2]} px; slots: title from y {ty:.1f} ({h_t:.1f} px), paragraph from y {py:.1f} ({h_p:.1f} px); at "
       f"960 x 540 (the low-resolution pass halves the picture) the title is {CARD2_TITLE_PX // 2} px and the text {CARD2_TEXT_PX // 2} px")
    _CARD2.update(layer=layer, sizes=[CARD2_TITLE_PX, CARD2_TEXT_PX], lines=lines, title_lines=title_lines, fonts=fam, ink=ink,
                  title_ink=ti, text_ink=pi2, italic_box=itb[0], pitch=(ts, ps))
    return layer


def card2_map(f):
    """The map picture the card fades from (frame 4128, the zoom out's last frame) or to (frame FADEHOLD0 = 4429 since
    section 32, the fade-out's opening hold), at full size, drawn by this renderer (cached)."""
    import io
    from PIL import Image
    if f not in _CARD2:
        bio = io.BytesIO()
        draw(G.plan.loc[f], bio, half=False)
        _CARD2[f] = np.asarray(Image.open(io.BytesIO(bio.getvalue())).convert("RGB")).astype(np.float32) / 255.0
    return _CARD2[f]


def card2_frame(r, out, half):
    from PIL import Image
    layer = card2_layer()
    g = float(r.card_g)
    src = card2_map(CARD2_0 - 1) if r.card_phase == "in" else card2_map(FADEHOLD0) if r.card_phase == "out" else None
    white = np.ones((H, W, 3), dtype=np.float32)
    base = white if src is None else src * (1 - g) + white * g
    arr = bv._over(base, layer, g)
    im = Image.fromarray(np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGB")
    (im.resize((W // 2, H // 2), Image.LANCZOS) if half else im).save(out, format="PNG")


_CARD = {}


def closing_layer():
    """The posted closing card (make_closing: 30 px text, 24 px sources, 30 px signature, 54 px gaps, centred) with this
    video's text and sources."""
    if "layer" in _CARD:
        return _CARD["layer"]
    if FR:      # builder VF: the approved French closing card of the posted region video (fr_posted_check) with the life table added
        assert S.CLOSE_TEXT == bv.CLOSE_TEXT == S.POSTED["bv.CLOSE_TEXT"], "the French closing text is not the approved one"
        assert S.CLOSE_SOURCES.replace(S.typo("SAAQ ;") + S.CLOSE_SOURCES_ADDED, "SAAQ.") == S.CLOSE_SOURCES_POSTED == bv.CLOSE_SOURCES \
            and S.CLOSE_SOURCES_ADDED == " Statistique Canada, tableau 13-10-0114-01 (table de mortalité, Québec, 2022–2024).", \
            "the French sources are not the approved ones with the life table added"
        fr_text_check([S.CLOSE_TEXT, S.CLOSE_ADDED, S.CLOSE_SOURCES, S.SIGNATURE], "closing card")
    else:
        assert S.CLOSE_TEXT == bv.CLOSE_TEXT, "the posted closing text has changed"
        added = " Statistics Canada, table 13-10-0114-01 (life table, Québec, 2022–2024)."
        assert S.CLOSE_SOURCES.replace("SAAQ;" + added, "SAAQ.") == bv.CLOSE_SOURCES, "the sources are not the posted ones with the life table added"
    text = S.CLOSE_TEXT + " " + S.CLOSE_ADDED
    x, wdt = 190, W - 380
    _, bx = bv._text_layer([(text, x, 100, 30, "normal", INK, 0, wdt, "left"), (S.CLOSE_SOURCES, x, 500, 24, "normal", GREY, 0, wdt, "left"),
                            (S.SIGNATURE, x, 800, 30, "bold", INK, 0, None, "left")])
    h = [b[3] - b[1] for b in bx]
    gap = 54
    y0 = (H - (sum(h) + 2 * gap)) / 2
    layer, bx = bv._text_layer([(text, x, y0, 30, "normal", INK, 0, wdt, "left"), (S.CLOSE_SOURCES, x, y0 + h[0] + gap, 24, "normal", GREY, 0, wdt, "left"),
                                (S.SIGNATURE, x, y0 + h[0] + gap + h[1] + gap, 30, "bold", INK, 0, None, "left")])
    assert bx[0][3] <= bx[1][1] and bx[1][3] <= bx[2][1] and bx[0][1] >= 20 and bx[2][3] <= H - 20, bx
    _CARD.update(layer=layer, boxes=bx, words=(len(text.split()), len(S.CLOSE_SOURCES.split())))
    return layer


def closing_frame(i, out, half):
    from PIL import Image
    layer = closing_layer()
    white = np.ones((H, W, 3), dtype=np.float32)
    arr = bv._over(white, layer, min(1.0, (i + 1) / 10))          # the posted fade: ten frames from white
    im = Image.fromarray(np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGB")
    (im.resize((W // 2, H // 2), Image.LANCZOS) if half else im).save(out)


# ------------------------------------------------------------------ the reused frames
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def reuse(mode, frames_dir, frames=range(0, 1964)):
    src = POSTED_FRAMES[mode]
    n = 0
    for f in frames:
        a, b = src / f"f_{f:05d}.png", frames_dir / f"f_{f:05d}.png"
        shutil.copyfile(a, b)
        assert sha(a) == sha(b), f
        n += 1
    return n


# ------------------------------------------------------------------ frames 0-1963 RE-RENDERED (protocol section 22)
def posted_timeline(f):
    """(kind, plan index k, first_k) of frame f of the posted timeline (frames 0-1963): the opening (0-179, made from the
    first year frame), the years from 180 with the first automobile's frame (k = 13) held at 194-282 (pulse frames
    h_1-h_8, then h_8), as build_video_region.main builds it."""
    if f < 180:
        return "open", 0, None
    if f <= 193:
        k = f - 180
        return "year", k, (0 if k == 13 else None)
    if f <= 282:
        return "hold", 13, min(f - 193, 8)
    return "year", f - 269, None


def _label_hook(rec):
    def hook(fig):
        r_ = fig.canvas.get_renderer()
        rec["boxes"] = []
        for t in fig.axes[0].texts:
            if t.get_text() == S.A15:
                e = t.get_window_extent(r_)
                rec["boxes"].append((float(e.x0), float(H - e.y1), float(e.x1), float(H - e.y0)))
        # builder VF: the boxes of every text drawn (the French check of frames 0-1963 compares the two languages outside them)
        tx = [t for t in fig.findobj(matplotlib.text.Text) if t.get_visible() and t.get_text().strip()]
        rec["tboxes"] = [(float(e.x0), float(H - e.y1), float(e.x1), float(H - e.y0)) for e in (t.get_window_extent(r_) for t in tx)]
        if _LANG_ACTIVE[0] == "fr":
            fr_text_check([t.get_text() for t in tx if t.get_gid() != "mapname"], "re-rendered frame")
        rec["buf"] = np.asarray(fig.canvas.buffer_rgba()).copy()
    return hook


def render_posted_year(k, first_k, anchor):
    """The posted year frame of plan index k drawn by the posted draw_year (posted orange A-15), its label anchored at
    `anchor`. Returns (the savefig PNG bytes, as the posted master frames were written; the canvas picture, from which the
    posted low-resolution frames were made; the label boxes in px)."""
    import io
    y, t, n = G.plan_years[k]
    rec = {}
    EnhFig.overlay, EnhFig.half = _label_hook(rec), False
    bv.A15_COLOUR = A15_POSTED
    bv._g.update(out_parts=[], out_labels=[], names=[], a15_labels=[anchor], view=(G.xl, G.yl, G.m_w))
    bio = io.BytesIO()
    try:
        bv.draw_year(y, t, n, bio, half=False, first_k=first_k)
    finally:
        EnhFig.overlay = None
        bv.A15_COLOUR = DARK
    _RE["tboxes_last"] = rec["tboxes"]           # builder VF: every text box of this frame (read by reused_arrays)
    return bio.getvalue(), rec["buf"], rec["boxes"]


_RE = {}


def _opening_parts():
    """The posted make_opening's ingredients, with the label at the owner's place: the first year frame (full), the bare
    map, the title and the second line. Builder VF: kept per language (the English parts in _RE itself, as before; the
    French in _RE["fr"]), with the boxes of every text (the title and the second line: their halos, 16 and 10 pt, reach
    about 11 and 7 px beyond their boxes)."""
    R = _RE if _LANG_ACTIVE[0] == "en" else _RE.setdefault("fr", {})
    if "full" not in R:
        import io
        from PIL import Image
        png, buf, boxes = render_posted_year(0, None, G.a15_anchor)
        tb_full = _RE["tboxes_last"]
        full = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(np.float32) / 255.0
        bare = np.ones_like(full)
        bare[MAP_TOP:MAP_BOTTOM] = full[MAP_TOP:MAP_BOTTOM]
        cx = W / 2
        title, b1 = bv._text_layer([(bv.OPEN_TITLE, cx, 345, bv.OPEN_TITLE_PX, "bold", INK, 16, None, "center")])
        sub, b2 = bv._text_layer([(bv.OPEN_SUB, cx, 490, bv.OPEN_SUB_PX, "normal", INK, 10, None, "center")])
        if _LANG_ACTIVE[0] == "fr":     # the posted make_opening's own asserts (its English frames were checked against the posted PNGs)
            assert b1[0][3] <= b2[0][1] and b1[0][1] >= MAP_TOP and b2[0][3] <= MAP_BOTTOM, "the French title block is not inside the map box"
            assert min(b1[0][0], b2[0][0]) >= 60 and max(b1[0][2], b2[0][2]) <= W - 60, ("the French title block is not 60 px from the edges", b1, b2)
            assert bv.OPEN_TITLE == S.POSTED["bv.OPEN_TITLE"] and bv.OPEN_SUB == S.POSTED["bv.OPEN_SUB"]
            fr_text_check([bv.OPEN_TITLE, bv.OPEN_SUB], "opening")
        R.update(full=full, bare=bare, title=title, sub=sub, boxes=boxes, tboxes_full=tb_full, title_boxes=[b1[0], b2[0]])
    return R


def reused_arrays(f):
    """Frame f (0-1963) re-rendered by the posted code with the « A-15 » label at the owner's place and the posted orange
    line. Returns (master picture as an array (RGBA from savefig, or RGB for the opening, as the posted master PNGs),
    master PNG bytes or None, low-resolution RGB array, label boxes)."""
    from PIL import Image
    kind, k, fk = posted_timeline(f)
    if kind == "open":
        R = _opening_parts()
        if f < 135:
            base, a1 = R["bare"], 1.0
            a2 = 0.0 if f < 75 else min(1.0, (f - 74) / 15)
        else:
            g = (f - 134) / 45
            base = R["bare"] * (1 - g) + R["full"] * g
            a1 = a2 = max(0.0, 1 - (f - 134) / 25)
        arr = bv._over(bv._over(base, R["title"], a1), R["sub"], a2)
        m8 = np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8)
        im = Image.fromarray(m8, "RGB")
        _RE["tboxes_frame"] = [(b_, TITLE_PAD) for b_ in R["title_boxes"]] + [(b_, TEXT_PAD) for b_ in R["tboxes_full"]]   # builder VF
        return m8, None, np.asarray(im.resize((W // 2, H // 2), Image.LANCZOS)), R["boxes"]
    import io
    png, buf, boxes = render_posted_year(k, fk, G.a15_anchor)
    _RE["tboxes_frame"] = [(b_, TEXT_PAD) for b_ in _RE["tboxes_last"]]                   # builder VF
    master = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))
    low = np.asarray(Image.fromarray(buf).convert("RGB").resize((W // 2, H // 2), Image.LANCZOS))
    return master, png, low, boxes


LABEL_PAD_MASTER, LABEL_PAD_LOW = 4, 4          # px beyond the text boxes (the white halo is 3 pt wide; antialiasing; Lanczos)


def label_mask(boxes, scale, shape, pad):
    m = np.zeros(shape, dtype=bool)
    for x0, y0, x1, y1 in boxes:
        xa, ya = int(np.floor(x0 * scale - pad)), int(np.floor(y0 * scale - pad))
        xb, yb = int(np.ceil(x1 * scale + pad)), int(np.ceil(y1 * scale + pad))
        m[max(0, ya):min(shape[0], yb), max(0, xa):min(shape[1], xb)] = True
    return m


def old_label_box():
    if "old" not in _RE:
        png, buf, boxes = render_posted_year(14, None, G.a15_anchor_posted)
        assert len(boxes) == 1
        _RE["old"] = boxes[0]
    return _RE["old"]


TEXT_PAD, TITLE_PAD = 4, 14         # builder VF: px beyond a text's box (antialiasing; the A-15 label's 3 pt halo) / the opening title's (16 pt halo)


def text_mask(boxes_pads, scale, shape):
    """label_mask with a pad per box: [((x0, y0, x1, y1), pad at 1920 x 1080)]; at 960 x 540 the pad is halved and 3 px
    added (Lanczos)."""
    m = np.zeros(shape, dtype=bool)
    for b_, p_ in boxes_pads:
        m |= label_mask([b_], scale, shape, p_ if scale == 1.0 else math.ceil(p_ / 2) + 3)
    return m


def check_reused_frame(f, write_dir=None, mode=None):
    """Frame f re-rendered, compared with the posted master PNG and the posted low-resolution PNG: every difference must
    lie inside the union of the old and new label boxes (padded). Optionally writes the frame of `mode` to write_dir.
    Builder VF, French: the posted frames are English, so the frame is drawn TWICE by the posted code: in English (and
    checked against the posted PNGs exactly as above), then in French; the French picture must equal the English one
    everywhere outside the boxes of the texts of either language (padded: TEXT_PAD, TITLE_PAD), i.e. the map, the dots,
    the strip's curves and every line are the posted ones and only the texts differ. The French frame is the one written."""
    if FR:
        assert _LANG_ACTIVE[0] == "fr"
        use_lang("en")
        try:
            res = check_reused_frame_en(f)
            en = _RE.pop("last_arrays")
            tb_en = list(_RE["tboxes_frame"])
        finally:
            use_lang("fr")
        from PIL import Image
        master, png, low, boxes = reused_arrays(f)
        tb_fr = list(_RE["tboxes_frame"])
        mk = tb_en + tb_fr + [(b_, LABEL_PAD_MASTER) for b_ in boxes + [old_label_box()]]
        mm = np.asarray(Image.fromarray(master).convert("RGB")).astype(np.int16)
        me = np.asarray(Image.fromarray(en[0]).convert("RGB")).astype(np.int16)
        dm = np.abs(mm - me).max(axis=2)
        dl = np.abs(low.astype(np.int16) - en[2].astype(np.int16)).max(axis=2)
        mk_m, mk_l = text_mask(mk, 1.0, dm.shape), text_mask(mk, 0.5, dl.shape)
        res.update(fr_vs_en_master_outside_max=int(dm[~mk_m].max()), fr_vs_en_low_outside_max=int(dl[~mk_l].max()),
                   fr_vs_en_master_inside_max=int(dm[mk_m].max()), fr_vs_en_masked_px=int(mk_m.sum()), text_boxes_en=len(tb_en), text_boxes_fr=len(tb_fr),
                   fr_label_box_px=tuple(round(v, 1) for v in boxes[0]))
        assert res["fr_label_box_px"] == res["new_box_px"], ("the A-15 label moved between the languages", f)
        _RE.setdefault("masks", {})[f] = mk
        if write_dir is not None or mode is not None:
            res["_mask"] = mk                           # returned to run_reused's process (popped there)
        _write_reused(f, write_dir, mode, master, png, low)
        return res
    return check_reused_frame_en(f, write_dir, mode)


def _write_reused(f, write_dir, mode, master, png, low):
    from PIL import Image
    if write_dir is not None:
        out = Path(write_dir) / f"f_{f:05d}.png"
        if mode == "master":
            if png is not None:
                out.write_bytes(png)                     # as the posted master year frames (savefig, RGBA)
            else:
                Image.fromarray(master, "RGB").save(out)  # as the posted opening frames (RGB)
        else:
            Image.fromarray(low, "RGB").save(out)


def check_reused_frame_en(f, write_dir=None, mode=None):
    """(The English check, unchanged: see check_reused_frame.)"""
    from PIL import Image
    master, png, low, boxes = reused_arrays(f)
    if FR:
        _RE["last_arrays"] = (master, png, low)
    assert len(boxes) == 1, (f, boxes)
    union = [old_label_box(), boxes[0]]
    pm = np.asarray(Image.open(POSTED_FRAMES["master"] / f"f_{f:05d}.png").convert("RGB")).astype(np.int16)
    pl = np.asarray(Image.open(POSTED_FRAMES["lowres"] / f"f_{f:05d}.png").convert("RGB")).astype(np.int16)
    mm = np.asarray(Image.fromarray(master).convert("RGB")).astype(np.int16)
    dm = np.abs(mm - pm).max(axis=2)
    dl = np.abs(low.astype(np.int16) - pl).max(axis=2)
    mk_m = label_mask(union, 1.0, dm.shape, LABEL_PAD_MASTER)
    mk_l = label_mask(union, 0.5, dl.shape, LABEL_PAD_LOW)
    res = dict(frame=f, kind=posted_timeline(f)[0], new_box_px=tuple(round(v, 1) for v in boxes[0]),
               master_outside_max=int(dm[~mk_m].max()), master_inside_max=int(dm[mk_m].max()), master_inside_changed_px=int((dm[mk_m] > 0).sum()),
               low_outside_max=int(dl[~mk_l].max()), low_inside_max=int(dl[mk_l].max()), low_inside_changed_px=int((dl[mk_l] > 0).sum()))
    _write_reused(f, write_dir, mode, master, png, low)
    return res


def _reused_work(f):
    return check_reused_frame(f, _W.get("fdir_reused"), _W["mode"])


def run_reused(mode, write_dir=None, workers=8):
    """All 1,964 frames re-rendered and checked (and written when write_dir is given)."""
    from multiprocessing import get_context
    t1 = time.time()
    ctx = get_context("spawn")
    rows = []
    with ctx.Pool(workers, initializer=_winit_reused, initargs=(mode, str(write_dir) if write_dir else "")) as pool:
        for i, r_ in enumerate(pool.imap_unordered(_reused_work, range(0, 1964), chunksize=4)):
            if FR:      # builder VF: each frame's text boxes, for the French master's decoded comparison (compare_reused)
                _RE.setdefault("masks", {})[r_["frame"]] = r_.pop("_mask")
            rows.append(r_)
            if (i + 1) % 400 == 0:
                say(f"     {i+1} of 1964 re-rendered and checked, {time.time()-t1:.0f} s")
    T_ = pd.DataFrame(rows).sort_values("frame").reset_index(drop=True)
    T_.to_csv(HERE / f"reused_frames_check{SFX}.csv", index=False)
    old = old_label_box()
    newb = T_.new_box_px.iloc[-1]
    if FR:      # builder VF: the French frames against the English ones drawn by the same code
        ok(len(T_) == 1964 and (T_.fr_vs_en_master_outside_max == 0).all() and (T_.fr_vs_en_low_outside_max == 0).all(),
           f"French: frames 0-1963 drawn in French by the posted code equal the same frames drawn in English everywhere outside the boxes of the "
           f"texts of either language (padded {TEXT_PAD} px, the opening title and line {TITLE_PAD} px; at 960 x 540 halved + 3 px) on all 1,964 "
           f"frames (largest difference outside: master {int(T_.fr_vs_en_master_outside_max.max())}, low-res {int(T_.fr_vs_en_low_outside_max.max())}; "
           f"inside, where the texts differ: {int(T_.fr_vs_en_master_inside_max.max())})")
    ok(len(T_) == 1964 and (T_.master_outside_max == 0).all() and (T_.low_outside_max == 0).all() and (T_.new_box_px == newb).all(),
       f"frames 0-1963 re-rendered by the posted code with the « A-15 » label at the owner's place ({time.time()-t1:.0f} s): on every one of the 1,964 "
       f"frames the difference from the posted master PNG and from the posted low-resolution PNG lies only inside the union of the old label box "
       f"{tuple(round(v, 1) for v in old)} and the new one {newb} px (each padded by {LABEL_PAD_MASTER} px at 1920 x 1080 and {LABEL_PAD_LOW} px at "
       f"960 x 540); largest difference outside: master {int(T_.master_outside_max.max())}, low-res {int(T_.low_outside_max.max())}; inside: master "
       f"{int(T_.master_inside_max.max())}, low-res {int(T_.low_inside_max.max())}; the label is drawn on all 1,964 frames (first frame 0)")
    return T_


def _winit_reused(mode, fdir):
    _winit(mode, fdir or ".")
    _W["fdir_reused"] = Path(fdir) if fdir else None


def label_dots_check(years=(1920, 1946, 1960, 1975, 1990, 2000, 2011, 2016, 2022, 2025)):
    """As builder C: dots under the moved label (its box padded by the halo and a dot's radius) at year ends, and the
    largest dot opacity there; the posted place beside it."""
    c = G.c
    xl, yl, m = G.xl, G.yl, G.m_w
    newb = _RE.get("newbox") or render_posted_year(14, None, G.a15_anchor)[2][0]
    _RE["newbox"] = newb
    oldb = old_label_box()
    px = (c.dxy[:, 0] - xl[0]) / m
    py = MAP_TOP + (yl[1] - c.dxy[:, 1]) / m
    pad = 1.5 + bv.RADIUS
    rows = []
    for Y in years:
        t = Y + 1.0
        alive = (c.birth <= t) & (c.death > t)
        n = int(G.T.total[Y])
        layer = A.dot_layer(A.dot_cover(c, alive, xl, yl, bv.RADIUS), bv.opacity_for(n), edge="linear")
        row = dict(year_end=Y)
        for name, b in (("new", newb), ("posted", oldb)):
            x0, y0, x1, y1 = b
            inb = alive & (px >= x0 - pad) & (px <= x1 + pad) & (py >= y0 - pad) & (py <= y1 + pad)
            sub = layer[int(np.floor(y0 - MAP_TOP)):int(np.ceil(y1 - MAP_TOP)) + 1, int(np.floor(x0)):int(np.ceil(x1)) + 1, 3]
            row[f"dots_under_{name}_label"] = int(inb.sum())
            row[f"max_dot_opacity_under_{name}_label"] = round(float(sub.max()), 4)
        rows.append(row)
    T_ = pd.DataFrame(rows)
    T_.to_csv(HERE / f"label_dots_check{SFX}.csv", index=False)
    say("   dots under the « A-15 » label (box + 2.5 px), new place / posted place, by year end: " +
        "; ".join(f"{r.year_end} {r.dots_under_new_label} / {r.dots_under_posted_label} (largest opacity {r.max_dot_opacity_under_new_label} / "
                  f"{r.max_dot_opacity_under_posted_label})" for r in T_.itertuples()))
    return T_


# ------------------------------------------------------------------ stills
def stills():
    STILLS.mkdir(parents=True, exist_ok=True)
    P = G.plan
    rows, files = [], []
    desc = {2300: "the clear: the strip fading out, the bar panel fading in", 2323: "the clear's last frame: the empty panel and its axis",
            2370: "battery-electric bar growing", 2413: "battery-electric bar complete", 2443: "battery-electric hold",
            2490: "hybrid bar growing at its right", 2563: "hybrid hold: two bars, axis to 160,000",
            2570: "the two small bars sliding right (7 of 15); the « other » bar growing behind the battery-electric bar, unlabelled",
            2580: "slide done; the axis growing with the « other » bar (100,000 and 300,000... see ticks)", 2620: "the « other » bar growing, the axis expanding",
            2683: "all three bars complete (axis to 2,301,700)", 2713: "the segment's last frame",
            2720: "the zoom in: the strip returning (7 of 15)", 2730: "the strip back, the panel gone",
            4128: "the zoom out's last frame (unchanged; the picture the title card fades in from)",
            4136: "the title card fading in from the map (8 of 15: g = 8/16)",
            4200: "the title card held (section 32's text; 270 frames held, 4144-4413)",
            4420: "the title card fading out to the map (7 of 15 out: g = 9/16)",
            4428: "the title card's last frame (g = 1/16: almost the map of frame 4429)",
            4429: "the fade-out's opening hold, first frame (was 4249)", 4488: "the fade-out's opening hold, last frame (was 4308)",
            4489: "the fade-out's first frame, 2026 (was 4309)", 4800: "fade-out, 2046 (was 4620)",
            5103: "the fade-out's last frame, end of 2066 (was 4923)", 5104: "the last hold, first frame: the three lines fading in (was 4924)",
            5298: "the last hold, last frame (was 5118)", 5299: "the closing card, first frame (1/10 from white; was 5119)",
            5418: "the closing card, last frame of the video (was 5238)"}
    if FR:      # builder VF: the French stills
        desc.update({0: "the opening: the French title alone (full opacity from frame 0)", 100: "the opening: the French title and its second line",
                     200: "the first automobile's hold (its French line in three lines)", 1500: "1981, a posted year frame in French (markers, status, strip)",
                     1964: "the onset hold's first frame: the legend and the onset line at 1/15", 2010: "the onset hold: the legend, the fuel line and the onset line at full opacity",
                     2200: "2023: the fuel line of 2023-2024", 2400: "the fuel segment: battery-electric bar growing (French counts and ticks)",
                     2600: "the fuel segment: the « other » bar growing", 2700: "the fuel segment's last hold: three bars, French counts",
                     2920: "the hold before the pan: legend box and names block (French box measured)", 3000: "the pan: names block, French width line",
                     3600: "the pan, city legs", 4500: "the fade-out, 2026: the strip widened, the two future labels beside the lines",
                     4535: "the fade-out, 2029: the 2027 milestone with its note", 4730: "the fade-out, 2042: the 2040 milestone (two lines)",
                     5250: "the last hold: the three French lines at full opacity", 5350: "the closing card (French, complete)"})
        desc[4200] = "the title card held (French, section 36; title at 68 px, section 38)"
    for f_ in desc:                       # the axis as planned, added to each description (section 27)
        if f_ in P.index and float(P.loc[f_, "panel_a"]) > 0:
            tk_ = [f"{v:,}" + ("" if a == 1 else f" ({a:.2f})") for v, a in parse_ticks(P.loc[f_, "bar_ticks"]) if a > 0]
            desc[f_] = desc[f_].split(" (100,000")[0] + f"; panel opacity {float(P.loc[f_, 'panel_a']):.2f}; axis to {float(P.loc[f_, 'bar_axis_top']):,.0f}, ticks " + ", ".join(tk_)
    only = next((a_.split("=", 1)[1] for a_ in ARGS if a_.startswith("--still=")), None)
    frames = [int(v) for v in only.split(",")] if only else STILL_FRAMES + EXTRA_STILLS
    jobs = []
    for f in frames:
        if f == 3420 and "--both-name-options" in ARGS:     # both street-name options (section 24, point 4), on request
            jobs += [(f, "crossfade", False), (f, "switch", True)]
        else:
            jobs.append((f, "", None))
    for f, tag, sw in jobs:
        out = STILLS / (f"still_f{f:05d}_{('posted_rerendered' if f <= 1963 else P.loc[f, 'part'].replace(' ', '_').replace(':', ''))}"
                        + (f"_names_{tag}" if tag else "") + ".png")
        if f <= 1963:
            t0_ = time.time()
            res = check_reused_frame(f, STILLS, "master")
            (STILLS / f"f_{f:05d}.png").rename(out)
            ok(res["master_outside_max"] == 0 and res["low_outside_max"] == 0,
               f"still of frame {f}: re-rendered by the posted code (label at the owner's place); outside the label boxes identical to the posted PNGs"
               + (" (drawn in English for this check)" if FR else ""))
            if FR:
                ok(res["fr_vs_en_master_outside_max"] == 0 and res["fr_vs_en_low_outside_max"] == 0,
                   f"French still of frame {f}: drawn in French by the posted code; outside the boxes of the texts of both languages ({res['text_boxes_en']} "
                   f"English, {res['text_boxes_fr']} French, padded) identical to the same frame drawn in English (largest difference inside "
                   f"{res['fr_vs_en_master_inside_max']})")
            rec = dict(frame=f, part="re-rendered posted frame", seconds_to_draw=round(time.time() - t0_, 2),
                       **{k_: v_ for k_, v_ in res.items() if k_ not in ("frame", "_mask")})
        else:
            row = P.loc[f].copy()
            if sw is not None:
                row["names_a_A"], row["names_a_B"] = spec_names(int(row.plan_frame), switch=sw)
            rec = draw(row, out)
            if sw is not None:
                rec.update(names_option=tag, names_a_A=round(float(row.names_a_A), 3), names_a_B=round(float(row.names_a_B), 3))
        if f == 2920:
            pb = dict(rec.get("panel_boxes", []))
            ok(pb.get("legend box") == legend_box_close() and pb.get("names box") == NAMES_BOX,
               f"frame 2920: the legend's box {pb.get('legend box')} and the names block {pb.get('names box')} as drawn = the boxes the offset kept clear")
        rec.update(file=out.name, what=desc.get(f, "") + (f" (street names: {tag})" if tag else ""))
        rows.append(rec)
        files.append(out.name)
        say(f"   still {out.name}: {desc.get(f, '')}; " + "; ".join(f"{k}: {v}" for k, v in rec.items() if k not in ("file", "what", "frame", "part")))
    if only:
        return rows
    pd.DataFrame(rows).to_csv(HERE / f"stills_check{SFX}.csv", index=False)
    if FR:
        sheet(files, STILLS / "contact_sheet_enhanced_render_fr.png",
              "Enhanced region video, FRENCH renderer stills (builders VF and VF2: card title 68 px, timeline of 5,419 frames): frames " + ", ".join(str(f) for f in STILL_FRAMES))
    else:
        sheet(files, STILLS / "contact_sheet_enhanced_render.png",
              "Enhanced region video, renderer stills (builder V4: the title card of section 32, timeline of 5,419 frames): frames " + ", ".join(str(f) for f in STILL_FRAMES))
    return rows


def check_segment_end():
    """The map at the segment's last frame (2713) against the end-of-2025 frame (2293): the dot layers, array-equal."""
    P = G.plan
    l1, n1, c1, _ = layer_wide(P.loc[2293])
    l2, n2, c2, _ = layer_fuel(P.loc[2713])
    ok(np.array_equal(l1, l2) and n1 == n2 == TOTAL_2025 and np.array_equal(c1, c2),
       f"frame 2713's dot layer is array-equal to frame 2293's ({n1:,} dots, the same classes and opacity): the map ends as at the end of 2025. "
       "The frames themselves differ in the header caption, the markers' area (« 2023 REM opens » at 2293, nothing at 2713: the rows are "
       "dropped) and the strip (at 2713 the bar panel in its place, section 27)")


def crops(files):
    """4 x crops of the label (nearest-neighbour enlargement) at CROP_FRAMES; red = the new label's box, blue = the posted
    label's box (outlines on the crops only, never in a frame)."""
    from PIL import Image, ImageDraw
    newb, oldb = _RE.get("newbox") or render_posted_year(14, None, G.a15_anchor)[2][0], old_label_box()
    for f in CROP_FRAMES:
        src = next(STILLS / n for n in files if n.startswith(f"still_f{f:05d}"))
        im = Image.open(src).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([newb[0], newb[1], newb[2], newb[3]], outline=(200, 0, 0))
        d.rectangle([oldb[0], oldb[1], oldb[2], oldb[3]], outline=(0, 120, 200))
        cx, cy = (newb[0] + oldb[0]) / 2 + 20, (newb[1] + oldb[3]) / 2
        box = (int(cx - 120), int(cy - 80), int(cx + 120), int(cy + 80))
        crop = im.crop(box)
        out = STILLS / f"crop_label_f{f:05d}_x4.png"
        crop.resize((crop.width * 4, crop.height * 4), Image.NEAREST).save(out)
        say(f"   crop {out.name}: frame {f}, pixels {box} enlarged 4 x; red = new label box {tuple(round(v, 1) for v in newb)}, "
            f"blue = posted label box {tuple(round(v, 1) for v in oldb)}")


def sheet(files, out, title):
    from PIL import Image, ImageDraw, ImageFont
    ims = [Image.open(STILLS / f).convert("RGB") for f in files]
    tw, th, cols, lab = 640, 360, 3, 30
    nrow = int(np.ceil(len(ims) / cols))
    sh = Image.new("RGB", (cols * tw, nrow * (th + lab) + 44), "white")
    d = ImageDraw.Draw(sh)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    except Exception:
        font = ImageFont.load_default()
    d.text((12, 8), title, fill="black", font=font)
    for i, (im, f) in enumerate(zip(ims, files)):
        x, y = (i % cols) * tw, 44 + (i // cols) * (th + lab)
        sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y + lab))
        d.text((x + 8, y + 4), f, fill="black", font=font)
    sh.save(out)
    say(f"   contact sheet {out.name}: {sh.size[0]} x {sh.size[1]}, {len(files)} stills")


# ------------------------------------------------------------------ the full render (frames, holds by copy, encode, checks)
def frame_key(r):
    """Frames with the same key are the same picture: holds are drawn once and copied."""
    if r.kind == "reused":
        return ("reused", int(r.frame))
    if r.kind == "card":
        return ("card", min(int(r.frame) - CLOSE0, 9))
    if r.kind == "card2":
        return ("card2", r.card_phase, round(float(r.card_g), 6))
    cols = ["kind", "data_time", "number_shown", "cam_cx_turned", "cam_cy_turned", "width_m", "legend_a", "fuel_a", "fuel_text", "flash_changes_a",
            "flash_retire_a", "onset_line_a", "fixed_line_a", "opening_line_a", "last_lines_a", "names_block_a", "road_shown", "place_shown",
            "a15_label_a", "strip_xmax", "future_lines_a", "posted_markers", "posted_marker_fade", "milestones", "change_pulses_active",
            "retire_pulses_active", "names_a_A", "names_a_B", "map_a", "a15_transition_u", "onset_highlight", "fuel_phase", "fuel_bev",
            "fuel_hybrid", "fuel_other", "segment_caption", "row_bev_a", "row_hybrid_a", "row_other_a", "fuel_mix_w", "strip_a", "panel_a",
            "bar_bev", "bar_hybrid", "bar_other", "bar_slide", "bar_axis_top", "bar_ticks", "bar_lab_a_bev", "bar_lab_a_hybrid", "bar_lab_a_other",
            "strip_text_a", "panel_text_a"] + (["future_labels_a"] if FR else [])     # builder VF: the French labels' own fade
    key = tuple((round(float(r[c_]), 6) if isinstance(r[c_], (float, np.floating)) else r[c_]) for c_ in cols)
    if r.change_pulses_active > 0 or r.retire_pulses_active > 0:
        key += (int(r.frame),)          # a frame with pulses is its own picture (their sizes change from frame to frame)
    return key


_W = {}


def _winit(mode, fdir):
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        load()
        build_plan()
    _W["mode"], _W["fdir"] = mode, Path(fdir)
    QUIET.append(1)


def build_plan_quiet():
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        build_plan()


def _work(f):
    r = G.plan.loc[f]
    out = _W["fdir"] / f"u_{f:05d}.png"
    rec = draw(r, out, half=(_W["mode"] == "lowres"))
    return f, rec


def full_render(mode):
    from multiprocessing import get_context
    t0 = time.time()
    workers = next((int(a.split("=", 1)[1]) for a in ARGS if a.startswith("--workers=")), 8)
    rng = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--frames=")), None)
    sample = next((int(a.split("=", 1)[1]) for a in ARGS if a.startswith("--sample=")), None)
    fdir = FRAMES_DIR[mode] if sample is None else RCACHE / "sample_check"
    srange = None
    if sample is not None:
        srange = tuple(int(v) for v in rng.split("-")) if rng else None      # --sample=N --frames=a-b: every Nth frame of a-b only (phase 7)
        rng = "sample"
    assert POSTED_CACHE not in fdir.parents
    if fdir.exists() and rng is None:
        shutil.rmtree(fdir)
    fdir.mkdir(parents=True, exist_ok=True)
    P = G.plan
    if sample is not None and srange is not None:
        todo = sorted(set(range(max(srange[0], 1964), srange[1] + 1, sample)) | set(f for f in STILL_FRAMES + EXTRA_STILLS if srange[0] <= f <= srange[1]))
    elif sample is not None:
        todo = sorted(set(range(1964, TOTAL, sample)) | set(f for f in STILL_FRAMES + EXTRA_STILLS if f >= 1964))
    elif rng is None:
        run_reused(mode, fdir, workers)                 # section 22: re-rendered (label moved), checked, written
        assert len(list(fdir.glob("f_*.png"))) == 1964
        todo = list(range(1964, TOTAL))
    else:
        a_, b_ = (int(v) for v in rng.split("-"))
        todo = list(range(max(a_, 1964), b_ + 1))
    keys = {}
    first_of = {}
    for f in todo:
        k = frame_key(P.loc[f])
        keys[f] = k
        first_of.setdefault(k, f)
    unique = sorted(set(first_of.values()))
    say(f"   {len(todo):,} frames to make, {len(unique):,} distinct pictures to draw ({workers} processes)")
    ctx = get_context("spawn")
    recs = {}
    t1 = time.time()
    # interleave the heavy close views among the processes
    order = sorted(unique, key=lambda f: (f % workers, f))
    with ctx.Pool(workers, initializer=_winit, initargs=(mode, str(fdir))) as pool:
        for i, (f, rec) in enumerate(pool.imap_unordered(_work, order, chunksize=2)):
            recs[f] = rec
            if (i + 1) % 200 == 0:
                say(f"     {i+1} of {len(unique)} drawn, {time.time()-t1:.0f} s")
    t_draw = time.time() - t1
    say(f"   {len(unique):,} pictures drawn in {t_draw:.0f} s ({t_draw/len(unique):.2f} s each with {workers} processes)")
    for f in todo:
        shutil.copyfile(fdir / f"u_{first_of[keys[f]]:05d}.png", fdir / f"f_{f:05d}.png")
    for f in unique:
        (fdir / f"u_{f:05d}.png").unlink()
    if sample is None:
        pd.DataFrame([dict(frame=f, drawn_as=first_of[keys[f]], **{k: v for k, v in recs[first_of[keys[f]]].items() if k not in ("frame",)}) for f in todo]).to_csv(
            HERE / f"render_records_{mode}{SFX}.csv", index=False)
    if sample is not None:
        T_ = pd.DataFrame([dict(frame=f, part=G.plan.loc[f, "part"], **{k: v for k, v in recs[f].items() if k not in ("frame", "part")}) for f in unique])
        T_.to_csv(HERE / (f"sample_check_{mode}_every{sample}" + (f"_f{srange[0]}-{srange[1]}" if srange else "") + f"{SFX}.csv"), index=False)
        say("   sampled frames by part (drawn, every overlay check passed): " + "; ".join(
            f"{p_} {len(g)} (mean {g.seconds_to_draw.mean():.2f} s, max {g.seconds_to_draw.max():.2f} s a picture in one process)" for p_, g in T_.groupby("part", sort=False)))
        shutil.rmtree(fdir)
        say(f"   sample frames deleted; wall time {t_draw:.0f} s for {len(unique)} pictures with {workers} processes")
        return
    if rng is not None:
        say(f"   test frames written to {fdir} (no encode)")
        return
    assert len(list(fdir.glob("f_*.png"))) == TOTAL
    mp4 = encode(mode, fdir)
    if mode == "master":
        post_master(fdir, mp4, t0)
    if "--keep-frames" not in ARGS:
        shutil.rmtree(fdir)
        say("   frames deleted")
    say(f"   run time {time.time()-t0:.0f} s")


def encode(mode, fdir):
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    mp4 = MP4_OUT[mode]
    OUTDIR.mkdir(parents=True, exist_ok=True)
    for crf in ((16,) if mode == "master" else (18, 20, 22, 24, 26, 28)):
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fdir / "f_%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", str(crf), "-preset", "slow" if mode == "master" else "medium", "-an", "-movflags", "+faststart", str(mp4)], check=True)
        mib = mp4.stat().st_size / 2 ** 20
        say(f"   encoded at crf {crf}, preset {'slow' if mode == 'master' else 'medium'}: {mib:.1f} MiB")
        if mode == "master" or mib < 30:
            break
    pr = subprocess.run([shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                         "stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames:format=duration,size", "-of", "default=nw=1", str(mp4)],
                        check=True, capture_output=True, text=True).stdout
    say("   ffprobe: " + " ".join(pr.split()))
    info = dict(line.split("=") for line in pr.split())
    ok((info["width"], info["height"]) == (("1920", "1080") if mode == "master" else ("960", "540")) and int(info["nb_read_frames"]) == TOTAL
       and abs(float(info["duration"]) - TOTAL / FPS) < 0.05 and info["r_frame_rate"] == "30/1" and info["codec_name"] == "h264"
       and info["pix_fmt"] == "yuv420p", f"the MP4 is h264, yuv420p, 30/1, {TOTAL:,} frames, {float(info['duration']):.6f} s, {info['width']} x {info['height']}, "
       f"{int(info['size']):,} bytes")
    compare_reused(mode, mp4)
    return mp4


def decode_frames(mp4, n, w, h):
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    p = subprocess.Popen([ff, "-loglevel", "error", "-i", str(mp4), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    size = w * h * 3
    for _ in range(n):
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        yield np.frombuffer(buf, dtype=np.uint8).reshape(h, w, 3)
    p.stdout.close()
    p.wait()


def compare_reused(mode, mp4):
    """The decoded frames 0-1963 of this MP4 against the posted MP4's decoded frames, MASKED to outside the label boxes
    (the union of the posted and new label boxes, padded as in the frame check): the largest difference outside, the
    frames that differ outside (H.264's look-ahead and rate control can change pixels away from a change: reported, not
    assumed away), and the largest difference inside."""
    w, h = (1920, 1080) if mode == "master" else (960, 540)
    scale, pad = (1.0, LABEL_PAD_MASTER) if mode == "master" else (0.5, LABEL_PAD_LOW)
    union = [old_label_box(), _RE.get("newbox") or render_posted_year(14, None, G.a15_anchor)[2][0]]
    mk = label_mask(union, scale, (h, w), pad)
    n, out_frames, worst_out, worst_out_f, worst_in, same_all = 0, [], 0, -1, 0, 0
    if FR:      # builder VF: against the posted ENGLISH video, masked frame by frame to outside the texts of either language
        assert len(_RE.get("masks", {})) == 1964, "the French comparison needs the text boxes of run_reused"
        say("   French: the decoded French frames 0-1963 are compared with the posted English video outside each frame's text boxes of both languages")
    for f, (a, b) in enumerate(zip(decode_frames(mp4, 1964, w, h), decode_frames(POSTED_MP4[mode], 1964, w, h))):
        if FR:
            mk = text_mask(_RE["masks"][f], scale, (h, w))
        d = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2)
        do, di = int(d[~mk].max()), int(d[mk].max())
        if do > 0:
            out_frames.append((f, do))
        if do > worst_out:
            worst_out, worst_out_f = do, f
        worst_in = max(worst_in, di)
        same_all += int(do == 0 and di == 0)
        n += 1
    assert n == 1964
    say(f"   decoded frames 0-1963 against the posted {POSTED_MP4[mode].name}, masked to outside the label boxes "
        f"{tuple(round(v, 1) for v in union[0])} and {tuple(round(v, 1) for v in union[1])} (+{pad} px): {n} frames compared; identical outside "
        f"the boxes on {n - len(out_frames)}, different outside on {len(out_frames)}" +
        (f" (frames {out_frames[0][0]}-{out_frames[-1][0]}; largest difference outside {worst_out} of 255 at frame {worst_out_f})" if out_frames else
         " (largest difference outside 0)") + f"; largest difference inside the boxes {worst_in}; identical everywhere on {same_all}")
    if out_frames:
        say("   frames differing outside the boxes (frame: largest difference): " + ", ".join(f"{f}: {d}" for f, d in out_frames[:200]) +
            (" ..." if len(out_frames) > 200 else ""))
    return dict(identical_outside=n - len(out_frames), different_outside=len(out_frames), largest_outside=worst_out, largest_inside=worst_in)


def decode_pick(mp4, frames, w, h):
    """The decoded pictures of the given frame indices (one sequential decode)."""
    want, got = set(frames), {}
    for i, a in enumerate(decode_frames(mp4, max(frames) + 1, w, h)):
        if i in want:
            got[i] = a.copy()
    assert set(got) == want, sorted(want - set(got))
    return got


def post_master(fdir, mp4, t0):
    """After the master's encode (frames still on disk): spot comparisons, the Pegasus copy with SHA-256, the stills
    decoded from the MP4."""
    from PIL import Image
    spot = [1964, 2400, 2490, 2683, 2920, FADEHOLD0, 4700 + CARD2_SHIFT, 5100 + CARD2_SHIFT, 5200 + CARD2_SHIFT]   # v3's spots, moved by 180 after the card
    keep = [0, 2490, 2683, 2920, 4200, 5100 + CARD2_SHIFT]   # master v4 (builder V4): v3's list, the card held at 4200, 5280 = v3's 5100
    got = decode_pick(mp4, sorted(set(spot + keep)), 1920, 1080)
    parts = []
    for f in spot:
        png = np.asarray(Image.open(fdir / f"f_{f:05d}.png").convert("RGB")).astype(np.int16)
        d = np.abs(got[f].astype(np.int16) - png)
        parts.append(f"{f}: largest {int(d.max())}, mean {d.mean():.3f}")
    say("   spot-decoded master frames against their PNGs (H.264 at crf 16): " + "; ".join(parts))
    sd = MASTER_STILLS_DIR                                      # master_v4_stills; builder VF, French: master_fr_v1_stills
    assert not sd.exists(), sd                                  # never write into an earlier master's stills
    sd.mkdir(parents=True, exist_ok=True)
    for f in keep:
        Image.fromarray(got[f], "RGB").save(sd / f"master_decoded_f{f:05d}.png")
    say(f"   stills decoded from the master MP4 (1920 x 1080): {', '.join(str(f) for f in keep)} -> {sd}")
    dst = Path("VLR_VIDEO_ARCHIVE") / mp4.name   # placeholder VLR_VIDEO_ARCHIVE: the archive folder that receives a copy of the master
    assert mp4.name == MP4_NAMES[LANG]["master"] and (not FR or not dst.exists()), (mp4.name, dst)   # builder VF: never over another master
    subprocess.run(["/bin/cp", "-f", str(mp4), str(dst)], check=True)
    h1, h2 = sha(mp4), sha(dst)
    ok(h1 == h2, f"the master copied to the Pegasus ({dst}); SHA-256 of both equal: {h1}")
    ck = HERE / f"checksums_{mp4.stem.replace('region_enhanced_', '')}.txt"
    assert ck.name == CHECKSUMS_NAME and not ck.exists()
    ck.write_text(f"{h1}  {mp4}\n{h2}  {dst}\n")
    say(f"   checksums written: {ck}")


# ------------------------------------------------------------------ main
def write_plan_csv(P):
    cols = ["frame", "seconds", "part", "kind", "data_time", "year_shown", "number_shown", "dots_drawn", "plan_frame", "cam_cx_turned", "cam_cy_turned",
            "cam_cx", "cam_cy", "width_m", "dot_radius_px", "dot_opacity", "map_a", "buildings_a", "names_a_A", "names_a_B", "legend_a", "legend_box_a",
            "fuel_a", "fuel_text", "flash_changes_a", "flash_retire_a", "onset_line_a", "fixed_line_a", "opening_line_a", "last_lines_a",
            "names_block_a", "road_shown", "place_shown", "a15_label_a", "strip_xmax", "future_lines_a", "header_caption", "status_line",
            "posted_markers", "posted_marker_fade", "milestones", "change_pulses_starting", "change_pulses_active", "retire_pulses_starting",
            "retire_pulses_active", "pulse_frame_rule", "a15_transition_u", "onset_highlight", "fuel_phase", "fuel_bev", "fuel_hybrid", "fuel_other",
            "segment_caption", "row_bev_a", "row_hybrid_a", "row_other_a", "fuel_mix_w", "card_phase", "card_g", "cam_offset_w", "strip_a",
            "panel_a", "strip_text_a", "panel_text_a", "bar_bev", "bar_hybrid", "bar_other", "bar_slide", "bar_axis_top", "bar_step", "bar_ticks", "bar_lab_a_bev", "bar_lab_a_hybrid",
            "bar_lab_a_other", "texts_shown"]
    if FR:                                      # builder VF: the French labels' own opacity, after the English columns
        cols = cols[:-1] + ["future_labels_a", "texts_shown"]
    real = R1.unrot(P[["cam_cx_turned", "cam_cy_turned"]].to_numpy(dtype=np.float64), G.c.centre)
    Q = P.assign(cam_cx=np.round(real[:, 0], 2), cam_cy=np.round(real[:, 1], 2))
    for c_ in ("dot_opacity", "map_a", "buildings_a", "names_a_A", "names_a_B", "legend_a", "legend_box_a", "fuel_a", "flash_changes_a", "flash_retire_a",
               "onset_line_a", "fixed_line_a", "opening_line_a", "last_lines_a", "names_block_a", "a15_label_a", "future_lines_a", "posted_marker_fade",
               "dot_radius_px", "data_time") + (("future_labels_a",) if FR else ()):
        Q[c_] = Q[c_].astype(float).round(5)
    for c_ in ("cam_cx_turned", "cam_cy_turned", "width_m", "strip_xmax"):
        Q[c_] = Q[c_].astype(float).round(2)
    Q[cols].to_csv(HERE / f"frame_plan{SFX}.csv", index=False)
    say(f"   frame_plan{SFX}.csv written: {len(Q):,} rows, {len(cols)} columns")


def main():
    t0 = time.time()
    RCACHE.mkdir(parents=True, exist_ok=True)
    OUTDIR.mkdir(parents=True, exist_ok=True)
    say(f"builders V2, V3 (phase 7) and V4 (section 32: the title card), enhanced region video renderer, mode « {MODE} »; started " + subprocess.run(["date"], capture_output=True, text=True).stdout.strip())
    if FR:
        say(f"   builder VF: FRENCH (--lang=fr): texts from strings_enhanced_fr.py; files written here with « _fr »; stills {STILLS.name}; MP4 "
            f"{MP4_OUT['lowres'].name} / {MP4_OUT['master'].name}; the opening title at {bv.OPEN_TITLE_PX} px bold (English 82); the right-hand "
            f"« largeur de la vue » line at {FR_RIGHT_PX} px (English 18); the title card's title at {CARD2_TITLE_PX_FR} px bold (English 82; "
            "builder VF2, protocol section 38)")
    load()
    P = build_plan()
    L = layout()
    if FR:
        say("   builder VF: the strip's future labels (French) beside the future lines, right-aligned at x " + "; ".join(
            f"« {' / '.join(ln)} » {len(ln)} line{'s' if len(ln) > 1 else ''}, x {xr - w_:.0f}-{xr:.0f}, y {yt:.0f}-{yt + h_:.0f}" for _, _, ln, xr, yt, w_, h_ in L.fut_labels)
            + f"; legend box of the close views (French, measured) {legend_box_close()}")
    say(f"   layout: legend block (years) wrapped at {L.years_width:.0f} px, bottom {L.years_bottom:.0f} px; fade-out block wrapped at {L.fade_width:.0f} px, "
        f"bottom {L.fade_bottom:.0f} px; onset line {len(L.onset[0])} lines at {NOTE_PX} px, {L.onset[1]:.0f} px wide, y {L.onset[2]:.0f}-{L.onset[3]:.0f}; "
        f"milestones from y {L.ms_top:.0f} (tallest group {L.ms_worst:.0f} px), text column at x {L.ms_text_x:.0f}, {L.ms_width:.0f} px wide; "
        f"fade-out opening line {len(L.opening[0])} lines, y {L.opening[2]:.0f}-{L.opening[3]:.0f}; last-hold lines (three, {LAST_PX} px) from y {L.last_top:.0f}, {L.last_width:.0f} px wide: "
        + ", ".join(f"{len(pp)} line{'s' if len(pp) > 1 else ''} y {t_:.0f}-{t_ + h_:.0f}" for pp, t_, h_ in zip(L.last_paras, L.last_tops, L.last_heights))
        + f" (fixed line's block ends at y {L.fade_bottom:.0f}); "
        f"names block {L.nb_w:.0f} x {L.nb_h:.0f} px at ({L.nb_x0}, {L.nb_y0:.0f})")
    write_plan_csv(P)
    if MODE == "plan":
        card2_layer()                     # the title card's text layer and its checks (no map is drawn)
    elif MODE == "stills":
        check_segment_end()
        if "--check-reused" in ARGS:
            workers = next((int(a_.split("=", 1)[1]) for a_ in ARGS if a_.startswith("--workers=")), 8)
            T_ = run_reused("lowres", None, workers)
            say(f"   label boxes: posted {tuple(round(v, 1) for v in old_label_box())}, new {T_.new_box_px.iloc[0]}; changed pixels inside the union, "
                f"master {int(T_.master_inside_changed_px.min())}-{int(T_.master_inside_changed_px.max())} a frame, low-res "
                f"{int(T_.low_inside_changed_px.min())}-{int(T_.low_inside_changed_px.max())}")
            label_dots_check()
        stills()
        cl = _CARD.get("boxes")
        if cl:
            say(f"   closing card: text {_CARD['words'][0]} words at 30 px, sources {_CARD['words'][1]} words at 24 px, signature 30 px (the posted sizes); "
                f"block from y {cl[0][1]:.0f} to {cl[2][3]:.0f} px of 1080")
    else:
        check_segment_end()
        full_render(MODE)
    say(f"run time {time.time()-t0:.0f} s; ended " + subprocess.run(["date"], capture_output=True, text=True).stdout.strip())
    if not any(a_.startswith("--still=") for a_ in ARGS):
        smp = next((a_.split("=", 1)[1] for a_ in ARGS if a_.startswith("--sample=")), None)
        frg = next((a_.split("=", 1)[1] for a_ in ARGS if a_.startswith("--frames=")), None)
        (HERE / (f"render_log_sample_check_every{smp}" + (f"_f{frg}" if frg else "") + f"{SFX}.txt" if smp else f"render_log_{MODE}{SFX}.txt")).write_text("\n".join(LOG) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
