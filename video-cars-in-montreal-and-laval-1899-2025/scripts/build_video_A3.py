"""The video « Cars in Montréal and Laval, 1899–2025 » (and, with --lang=fr, « L'automobile à Montréal et à Laval,
1899–2025 »): 3,075 frames at 30 frames a second, 102.5 seconds, silent. It is the companion folder's
build_video_A3.py (the video of the island alone) adapted for the island of Montréal and Laval.

The video is an illustration; an interpolated value is a model, not a count and never a forecast.

What it draws
  - an opening card of 6 s (the title over the empty map);
  - the two islands in a fixed view, one dot = one vehicle, half a second a year from 1899 to 2025, with a hold of
    3 s on the first automobile (November 21, 1899, in Montréal); the dots' opacity is 1 up to 20,000 vehicles and
    falls with the logarithm of the number to 0.12 at 1,315,523 (the largest total shown); a new dot is drawn
    larger for a few frames until the end of 1914; 33 historical events are shown at the lower left, for
    orientation only;
  - after the end of 2025 the close view of the island's video: a zoom in on the borough of
    Côte-des-Neiges–Notre-Dame-de-Grâce (a view 3,399 m wide, centred 550 m below the centroid of the borough's
    land on the turned map), a pan of 7,550 m to the right, and a zoom back out; no dot of Laval is in that view
    (asserted);
  - a closing card of 4 s.
The parts have fixed lengths (180, 1905, 89, 60, 180, 60, 181, 30, 180, 90, 120 frames), asserted at each run.
The frames are drawn by render_stills.draw_frame; the close view's map by underlay.py.

What it needs: the dots file (place_dots_two_islands.py), the table of the value shown each year, the municipal
limits, the OpenStreetMap extract; ffmpeg and ffprobe on the PATH. Locations: scripts/paths.py.

Run:  python scripts/build_video_A3.py [--lang=fr] [--master] [--frames-only] [--keep-frames]
      (960 x 540 by default; --master writes 1920 x 1080; the files go to the folder of VLR_OUT)
Stills only: --marker-stills, --opening-stills, --view-counts, --ref-set=<folder>.
If the folder <VLR_OUT>/island_ref_en (or island_ref_fr) holds the reference frames of the island's video (written
by the companion folder's build_video_A3.py --ref-set=<that folder> [--lang=fr]), the close view drawn here is
compared with them: the map box of the borough hold must be the same pixel for pixel.
"""
import shutil
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np
import pyogrio
import shapely

import paths
import render_stills as A
import video_helpers as B

VA = B

ROOT = paths.OUT
MASTER = "--master" in sys.argv          # the 1920 x 1080 master: the same frames written without the reduction
FRAMES = ROOT / ("frames_1080p" if MASTER else "frames_540p")
OPEN_TITLE_PX, OPEN_SUB_PX = 82, 44      # the longer title: 82 px is the largest whole size at which it stays 60 px clear of both edges
BOROUGH_CLEAR_PX = 775           # width of the white ground kept clear of street names under the borough line
WIDTH_LINE = "width of the view: {w} km; dots outside the view are not shown"
DEC = "."
LANG = next((a_.split("=", 1)[1] for a_ in sys.argv if a_.startswith("--lang=")), "en")      # en or fr
assert LANG in ("en", "fr")
_SFX = "" if LANG == "en" else "_fr"
MP4 = ROOT / (f"cars_in_montreal_and_laval_1899-2025_1080p{_SFX}.mp4" if MASTER else f"cars_in_montreal_and_laval_1899-2025_540p{_SFX}.mp4")
SIGNATURE_MEASURE = "khg,"            # a text with an ascender and a descender: the height the closing card is laid out with
COPY = None                          # no second copy of the encoded file
FPS = 30
PER_YEAR = 15                    # frames a year: half a second
YEARS = list(range(1899, 2026))
N_YEAR = PER_YEAR * len(YEARS)
FIRST_HOLD = 90                  # the frame where the dot of November 21, 1899 appears is shown for 3 s in all
END_HOLD, ZOOM, BOROUGH_HOLD, PAN_HOLD, LAST_HOLD = 60, 180, 60, 30, 90
# the close view is centred on the centroid of the borough's land moved toward the BOTTOM of the turned map (a
# negative value would move it up); its width and the length of the pan are fixed
CLOSE_SHIFT_DOWN_M = 550.0
CLOSE_WIDTH_M = 3399.0
PAN_FIXED_M = 7550.0             # to the right
PAN_FIXED_FRAMES = 181
PAN_DIRECTION = 1
PAN_MAX_M = 10_000.0             # the path examined; the pan ends at the farthest point still as full as the start
PAN_STEP_M = 50.0
PAN_FULL_S, PAN_MIN_S = 8.0, 4.0  # 8 s for 10 km, in proportion, not under 4 s
LIMIT = 20_000
BOROUGH = "Côte-des-Neiges-Notre-Dame-de-Grâce"        # as spelled in the City's file (NOM)
BOROUGH_LINE = "borough of Côte-des-Neiges–Notre-Dame-de-Grâce"
STREETS_OPEN = "The map drawn in the close view is today's."
STREETS_SRC = " Map of the close view: © OpenStreetMap contributors."
FROZEN = (180, 1905, 89, 60, 180, 60, 181, 30, 180, 90, 120)      # the lengths of the eleven parts, in frames (3,075 in all)

UNDERLAY = "map"                 # the close view is drawn over the map of underlay.py

# historical markers on the whole-view frames: first year, last year, text. For orientation only. Dates checked
# on December 8, 2026 against the English Wikipedia (1906: Québec's statute 6 Éd. VII c. 13, in force March 9, 1906).
MARKERS = [
    (1906, 1906, "Québec begins registering motor vehicles"),
    (1908, 1908, "Ford Model T"),
    (1912, 1912, "Sinking of the Titanic"),
    (1914, 1918, "First World War"),
    (1917, 1917, "Russian Revolution"),
    (1918, 1918, "Spanish flu"),
    (1924, 1924, "Montréal Forum opens"),
    (1929, 1929, "Stock market crash"),
    (1930, 1930, "Jacques-Cartier Bridge opens"),
    (1931, 1931, "Montréal Botanical Garden"),
    (1939, 1945, "Second World War"),
    (1952, 1952, "Television arrives in Montréal"),
    (1955, 1955, "Richard Riot"),
    (1959, 1959, "Last streetcars in Montréal"),
    (1962, 1962, "Champlain Bridge opens"),
    (1966, 1966, "Montréal métro opens"),
    (1967, 1967, "Expo 67"),
    (1969, 1969, "First crewed Moon landing"),
    (1973, 1973, "Oil crisis"),
    (1976, 1976, "Montréal Olympics"),
    (1980, 1980, "Québec referendum"),
    (1987, 1987, "Montréal Protocol signed"),
    (1993, 1993, "Canadiens win the Stanley Cup"),
    (1995, 1995, "Québec referendum"),
    (1998, 1998, "Ice storm"),
    (2001, 2001, "September 11 attacks"),
    (2002, 2002, "Municipal mergers"),
    (2006, 2006, "Demergers"),
    (2009, 2009, "BIXI launched"),
    (2012, 2012, "Student protests"),
    (2015, 2020, "Turcot interchange rebuilt"),
    (2020, 2020, "COVID-19 pandemic"),
    (2023, 2023, "REM opens"),
]
assert len(MARKERS) == 33
# French: type sizes in px, each the largest that fits
FR_SIZES = dict(title=68, sub=44, status=19.5, right=17.5, label1=15.5, label2=15.5, borough_clear=865)
MARKER_SIZES = {}                # (years, text) -> px, where one line needs a smaller type than MARKER_PX
MARKER_MIN_VIDEO_S = 2.0         # a marker cut by the end of 2025: at least this long on screen, the end hold included
MARKER_MIN_YEARS = 4.0           # no marker is visible for less than four years of data time (the end of 2025 excepted)
SHOW_MARKERS = "--no-markers" not in sys.argv
MARKER_FADE = 0.6                # years of data time = 9 frames = 0.3 s of video
MARKER_MAX = 3
MARKER_PX = 30
MARKER_X, MARKER_Y0, MARKER_PITCH = 28, 646, 42      # the block: lower left of the map box, in the open water
MARKERS_OPEN = "Historical events are shown for orientation only."


def marker_windows(verbose=False):
    """For each marker: (label of the years, name, start, end): it fades in over MARKER_FADE from the start of its
    first year, is shown to the end of max(last year, first year + 3), then fades out over MARKER_FADE. At most
    MARKER_MAX at once: when one more would appear, the oldest still showing leaves at that moment."""
    rows = []
    for first, last, name in sorted(MARKERS):
        years = str(first) if last == first else f"{first}–{last}"
        rows.append([years, name, float(first), float(max(last, first + 3) + 1)])
    for i, r in enumerate(rows):
        active = [q for q in rows[:i] if q[3] + MARKER_FADE > r[2]]
        while len(active) >= MARKER_MAX:
            oldest = min(active, key=lambda q: q[2])
            if verbose:
                print(f"  {oldest[0]} {oldest[1]} leaves early, at {r[2] - MARKER_FADE:g}, for {r[0]} {r[1]}")
            oldest[3] = r[2] - MARKER_FADE
            active.remove(oldest)
    return rows


MARKER_SLIDE = 5 / 15            # an arrival beside others: the older lines slide during the first 5 frames...
MARKER_LATE_FADE = 4 / 15        # ...and the newcomer fades in during the last 4 (5 + 4 = the 9 frames of MARKER_FADE)
MARKER_LINE_PX = 30


def markers_at(t):
    """The markers due at data time t, the newest first: (years, name, opacity, slot). The slot is the line's
    place counted from the top (0, 1, 2). A marker arriving alone fades in over MARKER_FADE. A marker arriving
    while others show: the older lines first slide down one slot (eased, MARKER_SLIDE), then the newcomer fades
    in on the cleared top slot (MARKER_LATE_FADE). When the oldest goes the others stay. No two lines with an
    opacity above 0.05 are ever closer than a line's height (asserted)."""
    wins = marker_windows()
    rows = []
    for years, name, start, end in wins:
        beside = any(s2 < start and e2 + MARKER_FADE > start for _, _, s2, e2 in wins)
        fin = (np.clip((t - start - MARKER_SLIDE) / MARKER_LATE_FADE, 0, 1) if beside
               else np.clip((t - start) / MARKER_FADE, 0, 1))
        a = float(fin * np.clip((end + MARKER_FADE - t) / MARKER_FADE, 0, 1))
        u = float(np.clip((t - start) / MARKER_SLIDE, 0, 1))
        rows.append((start, years, name, a, u * u * (3 - 2 * u)))        # the last: how far it has pushed the older
    res = []
    for start, years, name, a, _ in sorted(rows, reverse=True):
        if a > 0.02:
            slot = sum(push for s2, _, _, _, push in rows if s2 > start)
            res.append((years, name, a, slot))
    assert len(res) <= MARKER_MAX and all(r[3] <= MARKER_MAX - 1 + 1e-9 for r in res), (t, res)
    for i_, r1 in enumerate(res):
        for r2 in res[i_ + 1:]:
            if r1[2] > 0.05 and r2[2] > 0.05:
                assert abs(r1[3] - r2[3]) * MARKER_PITCH >= MARKER_LINE_PX, f"marker lines overlap at {t}: {r1} {r2}"
    return res


def marker_visibility(verbose=False):
    """Asserted: on the year frames, every marker is visible (opacity above 0.05) for at least
    MARKER_MIN_YEARS of data time, unless it is cut by the end of 2025. Returns the rows (years, name, first and
    last data time visible, years visible, frames, cut by the end of 2025)."""
    times = [y + (i + 1) / PER_YEAR for y in YEARS for i in range(PER_YEAR)]
    seen = {}
    for t in times:
        if int(np.ceil(t)) - 1 == 1899:
            continue
        for years, name, a, _ in markers_at(t):
            if a > 0.05:
                seen.setdefault((years, name), []).append(t)
    rows = []
    for first, last, name in sorted(MARKERS):
        years = str(first) if last == first else f"{first}–{last}"
        ts = seen.get((years, name), [])
        assert ts, f"marker never visible: {years} {name}"
        assert len(ts) == round((ts[-1] - ts[0]) * PER_YEAR) + 1, f"marker visible in two separate runs: {years} {name}"
        dur = len(ts) / PER_YEAR
        cut = ts[-1] >= 2026.0 - 1e-9
        rows.append((years, name, ts[0], ts[-1], dur, len(ts), cut))
        # a marker cut by the end of 2025 stays on the 60 held frames of the end of 2025 (copies of the last year
        # frame): it must be at full opacity there and be seen for at least MARKER_MIN_VIDEO_S of video in all
        if cut:
            a_last = [m_[2] for m_ in markers_at(2026.0) if (m_[0], m_[1]) == (years, name)]
            assert a_last == [1.0], f"{years} {name} is not at full opacity on the last year frame"
            assert (len(ts) + END_HOLD) / FPS >= MARKER_MIN_VIDEO_S, f"{years} {name}: under {MARKER_MIN_VIDEO_S} s of video"
        assert dur >= MARKER_MIN_YEARS - 1e-9 or cut, f"marker visible for {dur:.2f} years only: {years} {name}"
        if verbose:
            print(f"  {years:<10} {name:<42} visible {ts[0]:8.3f} to {ts[-1]:8.3f}: {dur:5.2f} years of data time "
                  f"({len(ts)} frames, {len(ts)/FPS:.2f} s)" + (f"   cut by the end of 2025; with the {END_HOLD} held "
                  f"frames {(len(ts) + END_HOLD)/FPS:.2f} s of video" if cut else ""))
    last = [(m_[0], m_[1]) for m_ in markers_at(2026.0)]
    assert last == [("2023", next(n_ for f_, _, n_ in MARKERS if f_ == 2023))], f"markers on the held frame of the end of 2025: {last}"
    return rows


def marker_extra(due):
    def extra(ax, fig, put_map):
        r = fig.canvas.get_renderer()
        for years, name, a, slot in due:
            y_px = MARKER_Y0 + slot * MARKER_PITCH
            px_ = MARKER_SIZES.get((years, name), MARKER_PX)
            y_px += (MARKER_PX - px_) * 0.5                       # a smaller line sits at mid-height of its slot
            t1 = fig.text(MARKER_X / A.W, 1 - y_px / A.H, years, fontsize=px_ * 72 / A.DPI, weight="bold",
                          color="#333333", va="top", ha="left", alpha=a)
            fig.text((t1.get_window_extent(r).x1 + 16) / A.W, 1 - y_px / A.H, name, fontsize=px_ * 72 / A.DPI,
                     color="#333333", va="top", ha="left", alpha=a)
    return extra


# the pulse on new dots, 1899-1914
PULSE_FRAMES = 8                 # a new dot is at its final size from the 8th frame after it appears
PULSE_A, PULSE_FULL_TO, PULSE_END = 4.0, 1911.0, 1915.0
FIRST_DOT = 1899.888


def pulse_factors(birth, t, first_k=None):
    """For dots born at the data times `birth`, the radius factor on the frame at data time t: A times the final
    radius on the frame where the dot first appears, easing out to 1 on the 8th frame after. A = 4 for dots born
    before 1911, falling linearly to 1 at 1915. first_k: the frame of the pulse for the first automobile's dot
    (its pulse plays during the hold, where the data time stands still); in later frames that dot is settled."""
    k = np.floor(t * PER_YEAR + 1e-6) - np.ceil(birth * PER_YEAR - 1e-6)
    is_first = np.abs(birth - FIRST_DOT) < 1e-9
    k = np.where(is_first, PULSE_FRAMES if first_k is None else first_k, k)
    k = np.clip(k, 0, PULSE_FRAMES)
    amp = np.where(birth < PULSE_FULL_TO, PULSE_A,
                   1 + (PULSE_A - 1) * np.clip((PULSE_END - birth) / (PULSE_END - PULSE_FULL_TO), 0, 1))
    e = 1 - (1 - k / PULSE_FRAMES) ** 2
    return 1 + (amp - 1) * (1 - e)
REF_YEARS = [240, 487, 600, 1061, 1323, 1657, 1830, 1904]


# the two cards: 180 and 120 frames
OPEN_TITLE = "Cars in Montréal and Laval, 1899–2025"
OPEN_SUB = "One dot for every motor vehicle registered on the two islands"
CLOSE_TEXT = ("Illustration based on official counts of registered motor vehicles. Values between published counts "
              "are interpolated. Dot positions are illustrative: vehicles are placed at random near buildings, in "
              "proportion to registrations by postal area in 2024 and a modelled rate by census area and do not show "
              "where any vehicle is kept, driven or parked. Historical events are shown for orientation only.")
CLOSE_SOURCES = ("Sources: Québec, Annuaire statistique; Dominion Bureau of Statistics; Régie de l'assurance "
                 "automobile du Québec; SAAQ. Buildings: Ville de Montréal and Québec (ministère des Affaires municipales et "
                 "de l'Habitation), assessment rolls. Map: © OpenStreetMap contributors.")
N_OPEN, N_CLOSE = 180, 120

if LANG == "fr":                 # every text drawn becomes French; sizes reduced by the least amount where needed
    import strings_fr as SFR
    A.TXT = dict(published=SFR.PUBLISHED, mixed=SFR.MIXED, model=SFR.MODEL, published_part=SFR.PUBLISHED_PART,
                 part_laval=SFR.PART_LAVAL, part_island=SFR.PART_ISLAND, caption_1899=SFR.CAPTION_1899,
                 caption_early=SFR.CAPTION_EARLY, caption=SFR.CAPTION, legend_solid=SFR.LEGEND_SOLID,
                 legend_dashed=SFR.LEGEND_DASHED, yticks=SFR.YTICKS)
    A.KINDS = SFR.KINDS
    A.fmt_int = SFR.fmt_int
    A.WRAP_SPLIT = " "
    A.LABEL_1, A.LABEL_2, A.SOURCE, A.CREDIT = SFR.LABEL_1, SFR.LABEL_2, SFR.SOURCE, SFR.CREDIT
    A.MODEL, A.NO_COUNT, A.FIRST, A.A_SCALE_TEXT = SFR.MODEL, SFR.NO_COUNT, SFR.FIRST, SFR.SCALE
    A.HEADER_CHECK = True
    _fs = {k_: float(v_) for a_ in sys.argv if a_.startswith("--fr-size=") for k_, v_ in [a_.split("=", 1)[1].split(":")]}
    A.LABEL_1_SIZE = _fs.get("label1", FR_SIZES["label1"]); A.LABEL_2_SIZE = _fs.get("label2", FR_SIZES["label2"])
    A.STATUS_SIZE = _fs.get("status", FR_SIZES["status"]); A.RIGHT_SIZE = _fs.get("right", FR_SIZES["right"])
    OPEN_TITLE_PX = _fs.get("title", FR_SIZES["title"]); OPEN_SUB_PX = _fs.get("sub", FR_SIZES["sub"])
    OPEN_TITLE, OPEN_SUB, CLOSE_TEXT, CLOSE_SOURCES = SFR.TITLE, SFR.SUB, SFR.CLOSE_TEXT, SFR.CLOSE_SOURCES
    BOROUGH_LINE, WIDTH_LINE, DEC = SFR.BOROUGH, SFR.WIDTH, ","
    BOROUGH_CLEAR_PX = FR_SIZES["borough_clear"]
    MARKERS = [(f_, l_, SFR.MARKERS[(f_, n_)]) for f_, l_, n_ in MARKERS]
    assert len(MARKERS) == 33
    A.NUMBER_CHECK = True
    A._WRAPPED[(SFR.FIRST, 620, 22, None)] = "\n".join(SFR.FIRST_LINES)     # the first automobile's line, broken by hand


def _text_layer(items):
    """Texts on a transparent 1920 x 1080 picture: items = (text, x, y of the top, size px, weight, colour, halo,
    wrap width or None, ha). Returns the RGBA array (0..1) and the boxes (x0, y0 from the top, x1, y1)."""
    import matplotlib.pyplot as plt
    from matplotlib import patheffects
    fig = plt.figure(figsize=(A.W / A.DPI, A.H / A.DPI), dpi=A.DPI)
    fig.patch.set_alpha(0.0)
    r = fig.canvas.get_renderer()
    boxes = []
    for text, x, y, size, weight, colour, halo, width, ha in items:
        assert size >= 15
        if width:
            t = A.wrap(fig, text, x, y, width, size, color=colour, weight=weight)
        else:
            t = fig.text(x / A.W, 1 - y / A.H, text, fontsize=size * 72 / A.DPI, weight=weight, color=colour,
                         ha=ha, va="top")
        if halo:
            t.set_path_effects([patheffects.withStroke(linewidth=halo, foreground="white", alpha=0.92)])
        e = t.get_window_extent(r)
        assert e.x0 >= 0 and e.y0 >= 0 and e.x1 <= A.W and e.y1 <= A.H, ("card text outside the picture", text[:40])
        assert " ".join(t.get_text().split()) == " ".join(text.split())
        boxes.append((e.x0, A.H - e.y1, e.x1, A.H - e.y0))
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba()).astype(np.float32) / 255.0
    plt.close(fig)
    return rgba, boxes


def _over(base, layer, alpha):
    a = layer[..., 3:4] * alpha
    return base * (1 - a) + layer[..., :3] * a


def _save(arr, out, half):
    from PIL import Image
    im = Image.fromarray(np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGB")
    if half:
        im = im.resize((A.W // 2, A.H // 2), Image.LANCZOS)
    im.save(out)


def make_opening(frames, half):
    """The opening, 180 frames, on the map of the first year frame (no dot yet): the title, at full opacity from
    frame 0 with no fade in, alone on frames 0-74, the line
    under it (75-134), then both fade out over 25 frames while the frame's own header, label, strip and base
    lines fade in over 45, so that frame 179 is the first year frame's picture without its dot-free difference."""
    from PIL import Image
    y, t, n = _g["plan"][0]
    assert n is None and not markers_at(t)
    tmp = frames / "open_first.png"
    draw_year(y, t, n, tmp, half=False)
    full = np.asarray(Image.open(tmp).convert("RGB")).astype(np.float32) / 255.0
    tmp.unlink()
    bare = np.ones_like(full)
    top, bot = A.MAP["top"], A.MAP["top"] + A.MAP["height"]
    bare[top:bot] = full[top:bot]                      # the map box alone on white
    cx = A.W / 2
    title, b1 = _text_layer([(OPEN_TITLE, cx, 318, OPEN_TITLE_PX, "bold", A.INK, 16, None, "center")])
    sub, b2 = _text_layer([(OPEN_SUB, cx, 458, OPEN_SUB_PX, "normal", A.INK, 10, None, "center")])
    assert b1[0][3] <= b2[0][1] and b1[0][1] >= top and b2[0][3] <= bot, "the title block is not inside the map box"
    for f in range(N_OPEN):
        if f < 135:
            base, a1 = bare, 1.0                    # the title at full strength from frame 0
            a2 = 0.0 if f < 75 else min(1.0, (f - 74) / 15)
        else:
            g = (f - 134) / 45
            base = bare * (1 - g) + full * g
            a1 = a2 = max(0.0, 1 - (f - 134) / 25)
        img = _over(_over(base, title, a1), sub, a2)
        _save(img, frames / f"f_{f:05d}.png", half)
    last = np.asarray(Image.open(frames / f"f_{N_OPEN - 1:05d}.png").convert("RGB")).astype(int)
    first_year = np.asarray(Image.open(frames / "y_00000.png").convert("RGB")).astype(int)
    diff = int(np.abs(last - first_year).max())
    assert diff <= 2, f"the last frame of the opening differs from the first year frame (largest difference {diff})"
    print(f"opening: {N_OPEN} frames; title « {OPEN_TITLE} » {OPEN_TITLE_PX:g} px bold, full opacity from frame 0, frames 0-134 (+ fade to 159); « {OPEN_SUB} » "
          f"44 px, frames 75-134 (+ fade); furniture fades in over frames 135-179; ASSERT OK: strings drawn, inside "
          f"the picture, 15 px or more; frame {N_OPEN - 1} against the first year frame: largest pixel difference "
          f"{diff} of 255")


def make_closing(frames, start, half):
    """The closing card, 120 frames: the disclaimer, the sources, the signature; left-aligned, vertically centred,
    fading in over the first 10 frames."""
    x, wdt = 190, A.W - 380
    if LANG == "fr":             # a fixed line pitch (each line its own text)
        import matplotlib.pyplot as plt
        fig = plt.figure(figsize=(A.W / A.DPI, A.H / A.DPI), dpi=A.DPI)
        l1 = A.wrap(fig, CLOSE_TEXT, x, 100, wdt, 30).get_text().split("\n")
        l2 = A.wrap(fig, CLOSE_SOURCES, x, 400, wdt, 24).get_text().split("\n")
        plt.close(fig)
        assert " ".join(l1) == CLOSE_TEXT and " ".join(l2) == CLOSE_SOURCES
        p1, p2, gap = 39.0, 31.2, 54                      # line pitch = 1.3 x the type size
        hgt = len(l1) * p1 + gap + len(l2) * p2 + gap + 30
        y0 = (A.H - hgt) / 2
        items = [(t_, x, y0 + i_ * p1, 30, "normal", A.INK, 0, None, "left") for i_, t_ in enumerate(l1)]
        ys = y0 + len(l1) * p1 + gap
        items += [(t_, x, ys + i_ * p2, 24, "normal", A.GREY, 0, None, "left") for i_, t_ in enumerate(l2)]
        items.append((A.SIGNATURE, x, ys + len(l2) * p2 + gap, 30, "bold", A.INK, 0, None, "left"))
        layer, bx = _text_layer(items)
        assert max(b_[2] for b_ in bx) <= x + wdt + 1
        white = np.ones((A.H, A.W, 3), dtype=np.float32)
        for f in range(N_CLOSE):
            _save(_over(white, layer, min(1.0, (f + 1) / 10)), frames / f"f_{start + f:05d}.png", half)
        print(f"closing (French): {N_CLOSE} frames; disclaimer {len(CLOSE_TEXT.split())} words in {len(l1)} lines at a fixed "
              f"pitch of {p1:g} px (30 px type), sources {len(CLOSE_SOURCES.split())} words in {len(l2)} lines at {p2:g} px "
              f"(24 px), signature; block from y {bx[0][1]:.0f} to {bx[-1][3]:.0f} px of 1080; ASSERT OK: strings drawn, "
              f"inside the picture, 15 px or more")
        return
    probe, bx = _text_layer([(CLOSE_TEXT, x, 100, 30, "normal", A.INK, 0, wdt, "left"),
                             (CLOSE_SOURCES, x, 400, 24, "normal", A.GREY, 0, wdt, "left"),
                             (SIGNATURE_MEASURE, x, 700, 30, "bold", A.INK, 0, None, "left")])
    h = [b[3] - b[1] for b in bx]
    gap1, gap2 = 54, 54
    y0 = (A.H - (sum(h) + gap1 + gap2)) / 2
    layer, bx = _text_layer([(CLOSE_TEXT, x, y0, 30, "normal", A.INK, 0, wdt, "left"),
                             (CLOSE_SOURCES, x, y0 + h[0] + gap1, 24, "normal", A.GREY, 0, wdt, "left"),
                             (A.SIGNATURE, x, y0 + h[0] + gap1 + h[1] + gap2, 30, "bold", A.INK, 0, None, "left")])
    white = np.ones((A.H, A.W, 3), dtype=np.float32)
    for f in range(N_CLOSE):
        _save(_over(white, layer, min(1.0, (f + 1) / 10)), frames / f"f_{start + f:05d}.png", half)
    print(f"closing: {N_CLOSE} frames; disclaimer {len(CLOSE_TEXT.split())} words (30 px), sources "
          f"{len(CLOSE_SOURCES.split())} words (24 px), signature; block from y {bx[0][1]:.0f} to {bx[2][3]:.0f} px of "
          f"1080; ASSERT OK: strings drawn, inside the picture, 15 px or more")




_g = {}


def ease(u):
    return u * u * (3 - 2 * u)


A_LOW, N_LOW, N_HIGH = 0.12, 20_000, 1_315_523    # opacity 1 up to N_LOW dots, A_LOW at N_HIGH (the largest total shown; asserted in main)
SHARE_YEARS = [1899, 1908, 1915, 1921, 1929, 1945, 1958, 1970, 1985, 2000, 2016, 2025]
A_YEARS = [1915, 1921, 1929, 1938, 1945, 1953, 1958, 1965, 1970, 1985, 2000, 2010, 2021, 2025]


def opacity_for(n):
    """The dots' opacity by the number shown: 1 to 20,000, then falling with its logarithm to 0.12 at 1,007,274."""
    f = float(np.clip(np.log(max(n or 1, 1) / N_LOW) / np.log(N_HIGH / N_LOW), 0.0, 1.0))
    return A_LOW ** f


def opacity_close(w, w_full, wf, a_island):
    """In the zoom: from the whole-island value at the full view to 1 at the closest view, linear in log-width."""
    t = float(np.clip(np.log(w_full / w) / np.log(w_full / wf), 0.0, 1.0))
    return a_island + t * (1.0 - a_island)


def plan_years(vals):
    """For every frame of the years: year, data time, number shown (15 frames a year)."""
    T = {y: int(v) for y, v in zip(YEARS, vals)}
    T[1898] = 0
    out = []
    for y in YEARS:
        for i in range(PER_YEAR):
            f = (i + 1) / PER_YEAR
            t = y + f
            n = (1 if t >= 1899.888 else None) if y == 1899 else int(round(T[y - 1] + f * (T[y] - T[y - 1])))
            out.append((y, t, n))
    return out


def radius_for(w, w_full):
    """Dot radius: 1.0 px at the full view, growing with the square root of the zoom, at most 2.0 px."""
    return float(min(2.0, A.A_RADIUS * np.sqrt(w_full / w)))


def camera(c0, w_full, cb, wf, direction, pan_m, PAN):
    """The camera after the end of 2025: (part, centre x, centre y, width) for every DRAWN frame."""
    c0 = np.asarray(c0); cb = np.asarray(cb)
    cp = cb + np.array([direction * pan_m, 0.0])
    cam = []
    for j in range(ZOOM):
        s = ease((j + 1) / ZOOM)
        cam.append(("zoom in", *(c0 + s * (cb - c0)), float(np.exp(np.log(w_full) + s * (np.log(wf) - np.log(w_full))))))
    cam.append(("borough hold", cb[0], cb[1], wf))
    for j in range(PAN):
        s = ease((j + 1) / PAN)
        cam.append(("pan", *(cb + s * (cp - cb)), wf))
    for j in range(ZOOM):
        s = ease((j + 1) / ZOOM)
        w = w_full if j == ZOOM - 1 else float(np.exp(np.log(wf) + s * (np.log(w_full) - np.log(wf))))
        cam.append(("zoom out", *(cp + s * (c0 - cp)), w))
    return cam


def _init(c0, w_full, cb, wf, direction, pan_m, PAN):
    c = A.load_common()
    alive25, _ = A.alive_at(c, 2025)
    _g.update(c=c, view=A.full_view(c), plan=plan_years(c.vals), alive25=alive25,
              cam=camera(c0, w_full, cb, wf, direction, pan_m, PAN), w_full=w_full, wf=wf)
    if UNDERLAY == "map":
        import underlay as U
        if LANG == "fr":
            U.CREDIT_MAP = SFR.CREDIT_MAP
        if LANG == "en":
            assert A.CREDIT.count("shoreline ©") == 1
            U.CREDIT_MAP = A.CREDIT.replace("shoreline ©", "shoreline and map ©")  # the close view's credit line
        cb_, cp_ = np.asarray(cb), np.asarray(cb) + np.array([direction * pan_m, 0.0])
        osm = U.load_osm(c, cb_)
        m = wf / A.W
        (xa, xb), (ya, yb) = B.view_of(cb_, wf)
        clear = [(xa + 18 * m, yb - 54 * m, xa + BOROUGH_CLEAR_PX * m, yb - 2 * m)]         # the borough line's white ground
        strip = (min(cb_[0], cp_[0]) - wf / 2, ya, max(cb_[0], cp_[0]) + wf / 2, yb)
        names, dropped = U.strip_names(osm, strip, m, keep_clear=clear)
        _g.update(osm=osm, names=names, names_dropped=dropped, U=U)


def _frame(key):
    c = _g["c"]
    kind, k = key
    if kind == "h":                  # the first automobile's hold: frames 1 to 8 of its dot's pulse, the data time still
        kf = next(i for i, p in enumerate(_g["plan"]) if p[2] is not None)
        draw_year(*_g["plan"][kf], FRAMES / f"h_{k:05d}.png", half=not MASTER, first_k=k)
        return key, None
    if kind == "y":
        y, t, n = _g["plan"][k]
        fk = 0 if (n is not None and _g["plan"][k - 1][2] is None) else None      # the first dot's first frame
        alive = draw_year(y, t, n, FRAMES / f"y_{k:05d}.png", half=not MASTER, first_k=fk)
        nm = len(markers_at(t)) if SHOW_MARKERS else 0
        if (k + 1) % PER_YEAR == 0:
            T = int(c.iv.value[y])
            assert int(alive.sum()) == T == n, (y, int(alive.sum()), T, n)
            return key, (y, T, int(alive.sum()), nm)
        return key, ("m", y, nm)
    return key, draw_tail(k, FRAMES / f"t_{k:05d}.png", half=not MASTER)


def draw_year(y, t, n, out, half=True, first_k=None):
    """A frame of the years: the whole island at data time t (year y being counted), the number n shown."""
    c = _g["c"]
    xlim, ylim, _ = _g["view"]
    assert y <= 2025 and t <= 2026.0 + 1e-9
    alive = (c.birth <= t) & (c.death > t)
    fac = None
    if t <= PULSE_END + 1e-9 and alive.any():
        fac = pulse_factors(c.birth[alive], t, first_k)
    if fac is not None and (fac > 1.0005).any():        # some dots are pulsing: they are drawn larger, by radius
        assert opacity_for(n) == 1.0
        idx = np.flatnonzero(alive)
        rad = np.round(A.A_RADIUS * fac / 0.05) * 0.05               # radii to the nearest 0.05 px
        cover = np.zeros((A.MAP["height"], A.MAP["width"]), dtype=np.float32)
        for r_ in np.unique(rad):
            m_ = np.zeros(len(alive), dtype=bool)
            m_[idx[rad == r_]] = True
            cover += A.dot_cover(c, m_, xlim, ylim, float(r_))
        layer = A.dot_layer(cover, 1.0, edge="linear")
        _g["pulse_max"] = max(_g.get("pulse_max", 0.0), float(rad.max()))
    else:
        layer = A.dot_layer(A.dot_cover(c, alive, xlim, ylim, A.A_RADIUS), opacity_for(n), edge="linear")
    video = dict(number=n, marker=(t - 1, n or 0), first=(y == 1899 and n is not None), half=half,
                 no_status=(n is None))
    due = markers_at(t) if SHOW_MARKERS else []
    assert not (due and y == 1899), "a marker in 1899, where the first automobile's line has the place"
    A.draw_frame(c, y, alive, xlim, ylim, [A.A_SCALE_TEXT], A.DOT_PX, out, ring=(y == 1899), video=video,
                 layer=layer, style="v3", extra=marker_extra(due) if due else None,
                 extra_musts=[s_ for years, name, *_ in due for s_ in (years, name)])
    return alive


def draw_tail(k, out, half=True):
    """A frame after the end of 2025 (zoom in, hold on the borough, pan, zoom out)."""
    c = _g["c"]
    part, cx, cy, w = _g["cam"][k]
    w_full, wf = _g["w_full"], _g["wf"]
    cen = np.array([cx, cy])
    xlim, ylim = B.view_of(cen, w)
    alive = _g["alive25"]
    narrow = w < w_full - 1e-6
    y, t, n = _g["plan"][-1]
    a = opacity_close(w, w_full, wf, opacity_for(n))
    layer = A.dot_layer(A.dot_cover(c, alive, xlim, ylim, radius_for(w, w_full)), a, edge="linear")
    right = [A.A_SCALE_TEXT] + ([WIDTH_LINE.format(w=B.width_text(w).replace(".", DEC))]
                                if narrow else [])
    strength = 2 * B.street_alpha(w, w_full, wf)        # 0 at the full view, 1 at the closest view
    line_ = BOROUGH_LINE if part == "borough hold" else None
    musts = [line_] if line_ else []
    if UNDERLAY == "map":
        U = _g["U"]
        m = w / A.W
        name_alpha = float(np.clip(np.log(U.NAMES_BELOW_M / w) / np.log(U.NAMES_BELOW_M / wf), 0.0, 1.0))
        bar = A.nice_bar(w)
        bar_box = shapely.box(xlim[0] + (1880 - bar / m - 14) * m, ylim[1] - 624 * m, xlim[0] + 1894 * m,
                              ylim[1] - 574 * m)
        under = lambda ax, xl, yl: U.draw_map(ax, _g["osm"], xl, yl, alpha=strength)
        streets, credit = None, (U.CREDIT_MAP if narrow else A.CREDIT)

        def extra(ax, fig, put_map):
            if line_:
                put_map(28, 144, line_, 22, 900, color="#9a3412")
            if name_alpha > 0.01:
                U.draw_names(ax, _g["names"], alpha=name_alpha, avoid=[bar_box], m=m)
    A.draw_frame(c, 2025, alive, xlim, ylim, right, 0, out, video=dict(number=n, marker=(t - 1, n), half=half),
                 layer=layer, streets=streets, credit=credit, style="v3", backing=narrow, extra=extra,
                 extra_musts=musts, underlay=under)
    return part, w, int((B.need_of(c, alive, cen) <= w).sum()), a


def main():
    t0 = time.time()
    if FRAMES.exists():
        shutil.rmtree(FRAMES)
    FRAMES.mkdir(parents=True)
    c = A.load_common()
    assert int(c.iv.value.max()) == N_HIGH, "N_HIGH is not the largest total of the record"
    xlim, ylim, m_per_px = A.full_view(c)
    c0 = np.array([(xlim[0] + xlim[1]) / 2, (ylim[0] + ylim[1]) / 2])
    w_full = xlim[1] - xlim[0]
    alive25, T25 = A.alive_at(c, 2025)

    # the opacity by the number shown, and what it does to the picture (computed, not judged by eye)
    print("opacity at the end of: " + "; ".join(f"{y} {opacity_for(int(c.iv.value[y])):.3f}" for y in A_YEARS))
    m = w_full / A.MAP["width"]
    gx = xlim[0] + (np.arange(A.MAP["width"]) + 0.5) * m
    gy = ylim[1] - (np.arange(A.MAP["height"]) + 0.5) * m
    GX, GY = np.meshgrid(gx, gy)
    real = B.unrot(np.column_stack([GX.ravel(), GY.ravel()]), c.centre)
    shapely.prepare(c.allland)
    land_px = shapely.contains_xy(c.allland, real[:, 0], real[:, 1]).reshape(GX.shape)
    print(f"land pixels of the map box at 1080p: {int(land_px.sum()):,}")
    print("end of year: number shown; opacity a; share of land pixels with dot opacity above 0.5; above 0.95")
    prev = None
    for y in SHARE_YEARS:
        al, T = A.alive_at(c, y)
        a_y = opacity_for(T)
        op = A.dot_layer(A.dot_cover(c, al, xlim, ylim, A.A_RADIUS), a_y, edge="linear")[..., 3][land_px]
        s5, s95 = 100 * float((op > 0.5).mean()), 100 * float((op > 0.95).mean())
        flag = "   <-- the share above 0.5 FELL while the number rose" if prev and s5 < prev[1] and T > prev[0] else ""
        print(f"  {y}: {T:>9,}; a {a_y:.3f}; {s5:5.2f} %; {s95:5.2f} %{flag}")
        prev = (T, s5)

    # the target: the centroid, on the land layer, of the borough
    lim = pyogrio.read_dataframe(A.LIMADMIN).to_crs(32188)
    hit = lim[lim.NOM == BOROUGH]
    assert len(hit) == 1, f"borough not found by NOM: {sorted(lim.NOM)}"
    part = shapely.make_valid(hit.geometry.iloc[0]).intersection(c.island_land)
    centroid = A.rot(shapely.get_coordinates(part.centroid), c.centre)[0]
    cb = centroid + np.array([0.0, -CLOSE_SHIFT_DOWN_M])       # down on the screen = minus y of the turned map
    wf, direction, pan_m, PAN = CLOSE_WIDTH_M, PAN_DIRECTION, PAN_FIXED_M, PAN_FIXED_FRAMES
    n_b = int((B.need_of(c, alive25, cb) <= wf).sum())
    n_c = int((B.need_of(c, alive25, centroid) <= wf).sum())
    names = lim.assign(g=lim.geometry)
    def where(p):
        q = shapely.Point(B.unrot(np.array([p]), c.centre)[0])
        m = names[names.contains(q)]
        return f"{m.NOM.iloc[0]} ({m.TYPE.iloc[0]})" if len(m) else "outside the island's municipal limits"
    cp = cb + np.array([direction * pan_m, 0.0])
    print(f"borough as found in the City's file: « {hit.NOM.iloc[0]} » ({hit.TYPE.iloc[0]}); its land on the land layer "
          f"{part.area/1e6:.2f} km2")
    print(f"close view: the borough's centroid on land moved {CLOSE_SHIFT_DOWN_M:g} m toward the bottom of the turned "
          f"map; width FIXED at {wf/1000:.3f} km; dots in view {n_b:,} (at the centroid itself: {n_c:,}); its centre is "
          f"in: {where(cb)}; full view {w_full/1000:.2f} km")
    print(f"pan FIXED: {pan_m/1000:.2f} km to the right in {PAN} frames ({PAN/FPS:.2f} s); the end view's centre is in: "
          f"{where(cp)}; halfway: {where(cb + np.array([direction * pan_m / 2, 0.0]))}")
    if "--view-counts" in sys.argv:             # the dots in the close views at the end of 2025, nothing else
        steps = np.arange(0.0, pan_m + 1e-6, PAN_STEP_M)
        cnt = [int((B.need_of(c, alive25, cb + np.array([direction * s_, 0.0])) <= wf).sum()) for s_ in steps]
        at = lambda s_: cnt[int(round(s_ / PAN_STEP_M))]
        print(f"end of 2025, view {wf/1000:.3f} km wide: borough hold {at(0):,}; at 5,000 m "
              f"along the pan {at(5000):,}; at the pan's end ({pan_m:g} m) {int((B.need_of(c, alive25, cp) <= wf).sum()):,}; "
              f"along the pan every {PAN_STEP_M:g} m: {min(cnt):,} to {max(cnt):,} (the largest at "
              f"{steps[int(np.argmax(cnt))]:g} m)")
        return 0
    if "--marker-stills" in sys.argv:           # stills of the historical markers, nothing else
        vt = lambda tau: 9.4667 + 0.5 * (tau - 1900.0)
        print("markers (data time; video seconds on the frozen timeline): appears, full from, full to, gone")
        wins = marker_windows(verbose=True)
        print(f"markers: {len(MARKERS)}; visible (opacity above 0.05) on the year frames:")
        vis = marker_visibility(verbose=True)
        print(f"ASSERT OK: every marker is visible for at least {MARKER_MIN_YEARS:g} years of data time, except "
              f"those cut by the end of 2025: " + ("; ".join(f"{r[0]} {r[1]} ({r[4]:.2f} years)" for r in vis if r[6]) or "none")
              + f"; shortest otherwise: {min(r[4] for r in vis if not r[6]):.2f} years")
        for years, name, st, en in wins:
            print(f"  {years:<10} {name:<30} {st:8.1f} {st+MARKER_FADE:8.1f} {en:8.1f} {en+MARKER_FADE:8.1f}   "
                  f"{vt(st):6.2f} s {vt(st+MARKER_FADE):6.2f} s {vt(en):6.2f} s {vt(en+MARKER_FADE):6.2f} s")
        plan = plan_years(c.vals)
        cnt = [len(markers_at(p[1])) for p in plan]
        runs, k0 = [], None
        for k_, n_ in enumerate(cnt + [0]):
            if n_ == 3 and k0 is None: k0 = k_
            if n_ != 3 and k0 is not None:
                runs.append((k0, k_ - 1)); k0 = None
        print(f"frames of the years with a marker: {sum(1 for n_ in cnt if n_)} of {len(cnt)}; with two: "
              f"{sum(1 for n_ in cnt if n_ == 2)}; with three: {sum(1 for n_ in cnt if n_ == 3)}; more than three: "
              f"{sum(1 for n_ in cnt if n_ > 3)}")
        for a_, b_ in runs:
            print(f"  three shown: data time {plan[a_][1]:.3f} to {plan[b_][1]:.3f} ({b_ - a_ + 1} frames; video "
                  f"{vt(plan[a_][1]):.2f} to {vt(plan[b_][1]):.2f} s)")
        _init(list(c0), w_full, list(cb), wf, direction, pan_m, PAN)
        T = {y_: int(v_) for y_, v_ in zip(YEARS, c.vals)}; T[1898] = 0
        if "--windows-only" in sys.argv:
            return 0
        taus = next((tuple(float(v_) for v_ in a_.split("=", 1)[1].split(",")) for a_ in sys.argv
                     if a_.startswith("--marker-times=")), (1917.5, 1941.0, 1969.5, 1976.5, 1999.0, 2020.5))
        out_dir = paths.out_dir(next((a_.split("=", 1)[1] for a_ in sys.argv if a_.startswith("--marker-dir=")),
                                     "stills_markers"))
        both = "--both-sizes" in sys.argv
        r_ = None
        for tau in taus:
            y_ = int(np.ceil(tau)) - 1
            f_ = tau - y_
            n_ = int(round(T[y_ - 1] + f_ * (T[y_] - T[y_ - 1])))
            o_ = out_dir / f"markers_{tau:.1f}.png"
            draw_year(y_, tau, n_, o_, half=False)
            if both:
                draw_year(y_, tau, n_, out_dir / f"markers_{tau:.1f}_960x540.png", half=True)
            print(f"{o_.name}: year shown {y_}; number {n_:,}; markers: " +
                  "; ".join(f"{a} {b} ({c_:.2f})" for a, b, c_, _ in markers_at(tau)))
        # the block's widest line against the island's land (the block lies in the open water at the lower left)
        import matplotlib.pyplot as plt
        fig = plt.figure(figsize=(A.W / A.DPI, A.H / A.DPI), dpi=A.DPI)
        r_ = fig.canvas.get_renderer()
        wmax = (0, "")
        for first, last, name in MARKERS:
            years = str(first) if last == first else f"{first}–{last}"
            t1 = fig.text(MARKER_X / A.W, 0.5, years, fontsize=MARKER_PX * 72 / A.DPI, weight="bold")
            t2 = fig.text((t1.get_window_extent(r_).x1 + 16) / A.W, 0.5, name, fontsize=MARKER_PX * 72 / A.DPI)
            e2 = t2.get_window_extent(r_)
            wmax = max(wmax, (float(e2.x1), f"{years} {name}"))
            hline = float(e2.height)
        plt.close(fig)
        x1b, y0b, y1b = int(np.ceil(wmax[0])), MARKER_Y0, int(np.ceil(MARKER_Y0 + 2 * MARKER_PITCH + hline))
        rows_ = slice(y0b - A.MAP["top"], min(y1b - A.MAP["top"], A.MAP["height"]))
        land_in = int(land_px[rows_, MARKER_X:x1b].sum())
        print(f"marker block: widest line « {wmax[1]} » ends at x = {wmax[0]:.0f} px; three lines occupy x {MARKER_X} to "
              f"{x1b}, y {y0b} to {y1b} of 1080 (the map box ends at {A.MAP['top'] + A.MAP['height']}, the label "
              f"paragraph starts at 778); land pixels of the island under that rectangle: {land_in:,}")
        assert y1b <= A.MAP["top"] + A.MAP["height"] + 6, "the marker block reaches the label paragraph"
        return 0
    if "--opening-stills" in sys.argv:          # frames 0 and 75 of the opening at full size, nothing else
        _init(list(c0), w_full, list(cb), wf, direction, pan_m, PAN)
        tmp = ROOT / "A3_opening_tmp"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir()
        draw_year(*_g["plan"][0], tmp / "y_00000.png", half=False)
        make_opening(tmp, half=False)
        out_dir = paths.out_dir(next((a_.split("=", 1)[1] for a_ in sys.argv if a_.startswith("--marker-dir=")),
                                     "stills_markers"))
        from PIL import Image
        f0 = np.asarray(Image.open(tmp / "f_00000.png").convert("RGB")).astype(int)
        f14 = np.asarray(Image.open(tmp / "f_00014.png").convert("RGB")).astype(int)
        assert int(np.abs(f0 - f14).max()) == 0, "frames 0 and 14 of the opening differ"
        for k_ in (0, 75):
            shutil.copyfile(tmp / f"f_{k_:05d}.png", out_dir / f"opening_frame_{k_:03d}.png")
            print(f"still: {out_dir / f'opening_frame_{k_:03d}.png'}")
        print("ASSERT OK: frames 0 to 14 of the opening are the same picture (frame 0 against frame 14: largest "
              "difference 0), the title at full opacity; frame 179 against the first year frame asserted above")
        shutil.rmtree(tmp)
        return 0
    if any(a_.startswith("--ref-set=") for a_ in sys.argv):     # a fixed set of frames at full size into a folder
        out_dir = Path(next(a_.split("=", 1)[1] for a_ in sys.argv if a_.startswith("--ref-set=")))
        out_dir.mkdir(parents=True, exist_ok=True)
        _init(list(c0), w_full, list(cb), wf, direction, pan_m, PAN)
        tmp = ROOT / "A3_refset_tmp"
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir()
        draw_year(*_g["plan"][0], tmp / "y_00000.png", half=False)
        make_opening(tmp, half=False)
        for f_ in (0, 75, 120, 179):
            shutil.copyfile(tmp / f"f_{f_:05d}.png", out_dir / f"open_{f_:03d}.png")
        make_closing(tmp, 1000, half=False)
        shutil.copyfile(tmp / "f_01060.png", out_dir / "closing.png")
        shutil.rmtree(tmp)
        kf = next(i for i, p_ in enumerate(_g["plan"]) if p_[2] is not None)
        draw_year(*_g["plan"][kf], out_dir / "first_automobile_hold.png", half=False, first_k=PULSE_FRAMES)
        extra_k = [int(v_) for a_ in sys.argv if a_.startswith("--ref-years=") for v_ in a_.split("=", 1)[1].split(",")]
        for k_ in REF_YEARS + extra_k:
            draw_year(*_g["plan"][k_], out_dir / f"y{k_}.png", half=False)
        draw_tail(ZOOM, out_dir / "borough_hold.png", half=False)
        draw_tail(ZOOM + 1 + 90, out_dir / "mid_pan.png", half=False)
        print(f"reference set written to {out_dir}: {len(list(out_dir.glob('*.png')))} frames")
        return 0

    vis = marker_visibility()
    print(f"ASSERT OK: each of the {len(vis)} markers is visible (opacity above 0.05) for at least {MARKER_MIN_YEARS:g} "
          f"years of data time (shortest {min(r[4] for r in vis if not r[6]):.2f}), except those cut by the end of 2025: "
          + ("; ".join(f"{r[0]} {r[1]} ({r[4]:.2f} years)" for r in vis if r[6]) or "none"))
    cam = camera(c0, w_full, cb, wf, direction, pan_m, PAN)
    assert cam[-1][3] == w_full and np.allclose(cam[-1][1:3], c0), "the camera does not return to the full view"
    # the close view (the hold and the pan) against the island's video
    isl25 = alive25 & (c.pool != "L"); lav25 = alive25 & (c.pool == "L")
    close = [k_ for k_, q_ in enumerate(cam) if q_[0] in ("borough hold", "pan")]
    nL = [int((B.need_of(c, lav25, np.array(cam[k_][1:3])) <= cam[k_][3]).sum()) for k_ in close]
    nI = [int((B.need_of(c, isl25, np.array(cam[k_][1:3])) <= cam[k_][3]).sum()) for k_ in close]
    assert max(nL) == 0, "a Laval dot in the close view"
    zl = [(q_[3], int((B.need_of(c, lav25, np.array(q_[1:3])) <= q_[3]).sum())) for q_ in cam if q_[0] == "zoom in"]
    w_first = max((w_ for w_, n_ in zl if n_ == 0), default=None)
    print(f"ASSERT OK: no Laval dot (pool L) is in view on any of the {len(close)} drawn frames of the borough hold and the pan "
          f"(island dots in view there: {min(nI):,} to {max(nI):,}; at the hold {nI[0]:,}); in the zoom in the last Laval dot "
          f"leaves the view when it is {w_first/1000:.2f} km wide")
    ref_dir = paths.OUT / ("island_ref_fr" if LANG == "fr" else "island_ref_en")
    if not (ref_dir / "borough_hold.png").exists() or not (ref_dir / "mid_pan.png").exists():
        print(f"not compared with the island's video: no reference frames in {ref_dir} (they are written by the "
              f"companion folder's build_video_A3.py --ref-set=<that folder>, with --lang=fr for the French set)")
    else:
        import tempfile
        from PIL import Image as _Im
        _init(list(c0), w_full, list(cb), wf, direction, pan_m, PAN)
        with tempfile.TemporaryDirectory(dir=ROOT) as td_:
            for name_, k_, tol_ in (("borough_hold", ZOOM, (0, 0)), ("mid_pan", ZOOM + 1 + 90, (3, 200))):
                draw_tail(k_, Path(td_) / "x.png", half=False)
                a_ = np.asarray(_Im.open(Path(td_) / "x.png").convert("RGB")).astype(int)
                b_ = np.asarray(_Im.open(ref_dir / f"{name_}.png").convert("RGB")).astype(int)
                d_ = np.abs(a_ - b_).max(axis=2)[A.MAP["top"]:A.MAP["top"] + A.MAP["height"]]
                print(f"  {name_} at full size against the island video's reference frame ({ref_dir.name}/{name_}.png), map box: "
                      f"largest difference {int(d_.max())} of 255 in {int((d_ > 0).sum())} pixels")
                assert d_.max() <= tol_[0] and (d_ > 0).sum() <= tol_[1], f"the {name_}'s map box differs from the island video's"
        print("ASSERT OK: the map box of the borough hold is the island video's pixel for pixel, the mid-pan frame's within the "
              "island build's own tolerance for zoomed frames (3 of 255 in at most 200 pixels): the same dots, map and names")
    plan = plan_years(c.vals)
    assert len(plan) == N_YEAR and max(p[1] for p in plan) <= 2026.0 + 1e-9
    k_first = next(k for k, p in enumerate(plan) if p[2] is not None)
    keys = ([("y", k) for k in range(N_YEAR)] + [("h", j) for j in range(1, PULSE_FRAMES + 1)] +
            [("t", k) for k in range(len(cam))])
    res, t_render = VA.render_pool(_frame, _init, (list(c0), w_full, list(cb), wf, direction, pan_m, PAN), keys)
    if res is None:
        return 1
    res = dict(res)
    assert set(res) == set(keys), "a frame is missing"
    checks = [res[("y", k)] for k in range(N_YEAR) if res[("y", k)][0] != "m"]
    assert [r[0] for r in checks] == YEARS
    nmk = [res[("y", k)][-1] for k in range(N_YEAR)]
    assert max(nmk) <= MARKER_MAX and all(n_ == 0 for k, n_ in enumerate(nmk) if plan[k][0] == 1899)
    print(f"ASSERT OK (markers {'ON' if SHOW_MARKERS else 'OFF'}): year frames with a marker {sum(1 for n_ in nmk if n_)}, "
          f"with two {sum(1 for n_ in nmk if n_ == 2)}, with three {sum(1 for n_ in nmk if n_ == 3)}, never more; none "
          f"in 1899; the markers due on a frame are among its asserted label strings; no two lines with an opacity above 0.05 closer than 30 px on any year frame; none is drawn on the zoom, "
          f"the pan, the later holds or the cards (those frames are drawn by another function)")
    print(f"ASSERT OK at the {len(checks)} year-end frames: living dots == number shown == the record's value "
          f"(one dot = one vehicle, opacity 1, every living dot drawn)")
    tail = [res[("t", k)] for k in range(len(cam))]
    for name in ("zoom in", "borough hold", "pan", "zoom out"):
        sub = [r for r in tail if r[0] == name]
        print(f"  {name}: {len(sub)} drawn frame(s); width {min(r[1] for r in sub)/1000:.3f} to "
              f"{max(r[1] for r in sub)/1000:.3f} km; dots in view {min(r[2] for r in sub):,} to "
              f"{max(r[2] for r in sub):,}; opacity {min(r[3] for r in sub):.3f} to {max(r[3] for r in sub):.3f}")
    a25 = opacity_for(T25)
    assert all(r[3] == 1.0 for r in tail if r[0] in ("borough hold", "pan")), "opacity not 1 in the close view"
    assert abs(tail[-1][3] - a25) < 1e-12, "the zoom out does not return to the whole-island opacity"
    assert tail[-1][1] == w_full and tail[-1][2] == T25, "the last frame is not the full view with every dot"
    print(f"ASSERT OK: the width returns exactly to the full view ({tail[-1][1]/1000:.3f} km) with all "
          f"{tail[-1][2]:,} dots in view; the label strings were asserted on every drawn frame ({len(res)}); no data "
          f"time after the end of 2025")

    # the sequence of frames
    seq = [FRAMES / f"y_{k:05d}.png" for k in range(k_first + 1)]
    # the hold on the first automobile, 90 frames in all as before: its first frame (the dot at 4 times its size),
    # 8 frames of the pulse playing out, then the settled frame repeated
    hold = ([FRAMES / f"h_{j:05d}.png" for j in range(1, PULSE_FRAMES + 1)] +
            [FRAMES / f"h_{PULSE_FRAMES:05d}.png"] * (FIRST_HOLD - 1 - PULSE_FRAMES))
    assert len(hold) == FIRST_HOLD - 1 == 89
    seq += hold
    seq += [FRAMES / f"y_{k:05d}.png" for k in range(k_first + 1, N_YEAR)]
    seq += [FRAMES / f"y_{N_YEAR - 1:05d}.png"] * END_HOLD
    t_ = lambda k: FRAMES / f"t_{k:05d}.png"
    seq += [t_(k) for k in range(ZOOM)]
    seq += [t_(ZOOM)] * BOROUGH_HOLD
    seq += [t_(ZOOM + 1 + k) for k in range(PAN)]
    seq += [t_(ZOOM + PAN)] * PAN_HOLD
    seq += [t_(ZOOM + 1 + PAN + k) for k in range(ZOOM)]
    seq += [t_(len(cam) - 1)] * LAST_HOLD
    parts = [("opening card", VA.OPEN_S * FPS), ("years 1899-2025, 15 frames a year", N_YEAR),
             ("added hold on the first automobile (90 frames shown in all)", FIRST_HOLD - 1),
             ("hold, end of 2025", END_HOLD), ("zoom in", ZOOM), ("hold on the borough", BOROUGH_HOLD), ("pan", PAN),
             ("hold after the pan", PAN_HOLD), ("zoom out", ZOOM), ("last hold", LAST_HOLD),
             ("closing card", VA.CLOSE_S * FPS)]
    n_total = sum(n for _, n in parts)
    assert tuple(n for _, n in parts) == FROZEN and n_total == 3075, "the timeline differs from the frozen one"
    print(f"ASSERT OK: the parts and their frame counts are the frozen ones {FROZEN} ({n_total} frames)")
    assert len(seq) == n_total - VA.OPEN_S * FPS - VA.CLOSE_S * FPS
    start = VA.OPEN_S * FPS
    for i, src in enumerate(seq):
        shutil.copyfile(src, FRAMES / f"f_{start + i:05d}.png")
    assert VA.OPEN_S * FPS == N_OPEN and VA.CLOSE_S * FPS == N_CLOSE
    print("parts (frames): " + "; ".join(f"{name} {n}" for name, n in parts) + f"; total {n_total} = "
          f"{n_total/FPS:.2f} s")
    acc = VA.OPEN_S * FPS + N_YEAR + FIRST_HOLD - 1          # the added hold lies inside the years
    tt = {"opening card": 0.0, "years 1899-2025 (with the 3 s on the first automobile)": VA.OPEN_S}
    for name, n in parts[3:]:
        tt[name] = acc / FPS; acc += n
    assert acc == n_total
    print("start times (s): " + "; ".join(f"{name} {v:.2f}" for name, v in tt.items()) + f"; end {acc/FPS:.2f}")
    print(f"the dot of November 21, 1899 appears at {(VA.OPEN_S * FPS + k_first)/FPS:.2f} s and is held to "
          f"{(VA.OPEN_S * FPS + k_first + FIRST_HOLD)/FPS:.2f} s")
    _init(list(c0), w_full, list(cb), wf, direction, pan_m, PAN)
    make_opening(FRAMES, half=not MASTER)
    make_closing(FRAMES, VA.OPEN_S * FPS + len(seq), half=not MASTER)
    if UNDERLAY == "map":
        print(f"names of the close view, placed once for the strip of the hold and the pan: {len(_g['names'])} labels of "
              f"{len(set(n_['name'] for n_ in _g['names']))} streets: " +
              "; ".join(sorted(set(n_['name'] for n_ in _g['names']))))
        print(f"  labels not placed (overlap with a label of a higher rank or with the borough line's ground, or no "
              f"room in the strip): {len(_g['names_dropped'])}: " + "; ".join(sorted(set(_g['names_dropped']))))
    if MASTER:
        VA.finish(FRAMES, MP4, COPY, t_render, n_total, len(res), crfs=(16,), preset="slow", size=(A.W, A.H),
                  max_mb=10 ** 9)
    else:
        VA.finish(FRAMES, MP4, COPY, t_render, n_total, len(res))
    print(f"run time: {time.time()-t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
