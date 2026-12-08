#!/usr/bin/env python3
"""Three alternative MIDI backing tracks (strings, jazz quartet, synthesizers) for the silent video of the long record
of registered vehicles on the island of Montréal, paced exactly to its timeline, with a cue sheet.

The video is an illustration; an interpolated value is a model, not a count and never a forecast. Nobody listened to these files when they were
written: they are drafts for a composer to work from.

Conventions: MIDI written by hand with `struct` (no library);
PPQ 480; a tempo map whose sections start exactly on the video's cuts; a marker (meta event) per section; NO SMPTE
offset event; a second, time-exact copy of each file at one fixed tempo (*_fixed.mid, 120 bpm) as the fallback; one
instrument per track, with a track name and a General MIDI program change (drums on channel 10).

In Logic: project at 30 fps, bar 1 at 00:00:00:00; drag the file in at bar 1; Import Tempo for the first file only
(the three styles share ONE tempo map, so any of them will do); Create Track Stack › Summing Stack for one music
fader. If the tempo import goes wrong, use the *_fixed.mid copy in a project at a constant 120 bpm: its notes fall
at the same times, its bar lines mean nothing.

The frame common to the three styles:
  bars 1–3   opening card and the empty map of 1899 (12 beats; the last half bar at least is silent)
  bar 4      THE FIRST AUTOMOBILE: the accent on beat 1, at 6.433 s, ringing alone for the hold
  bar 5 on   the years at 120 bpm, ONE BEAT A YEAR, one bar four years; bar 5 beat 1 is the END of 1899
             (9.4667 s = frame 284), so that every beat falls on a year end: 9.4667 + 0.5 × (y − 1899).
             The picture leaves the hold one frame earlier (9.433 s); a marker is placed there.
             Phrases of 5 bars = 20 years (1900, 1920, … 2000), then 2020–2023 and a 2/4 bar for 2024–2025.
  then       hold on the island, zoom in, hold, pan, hold, zoom out, last hold, closing card.
The density follows the count: `island_values_by_year_1899-2025.csv` -> log10(value) -> a level from 0 to 1 (piecewise linear
in log10, see LEVEL_KNOTS) -> a stage from 1 to 8 (which voices play, register) and the velocities; the change of
the level over a bar gives the motion (0 static … 3 active: the note density). Both are printed.

Every time of the timeline is a named constant below; everything is rebuilt from them.

Needs: no package beyond the standard library; the table of the value shown each year.
Run:  python scripts/music/backing_tracks.py
  ->  <VLR_OUT>/music/vehicles_long_record_backing_{strings,jazz,synth}.mid (+ _fixed.mid), cue_sheet.md, checks.txt
"""
import csv
import math
import shutil
import struct
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths

# ------------------------------------------------------------------ the video's timeline, in seconds
FPS = 30
T_OPEN = 0.000            # opening card
T_1899 = 6.000            # the year 1899 begins, an empty map
T_FIRST_AUTO = 6.433      # the first automobile: one dot, and the picture holds
T_YEARS_RUN = 9.433       # the picture leaves the hold; the years run
T_END_OF_1899 = 9.4667    # the end of the first year; the end of year y is T_END_OF_1899 + YEAR_S * (y - YEAR_FIRST)
YEAR_S = 0.5
YEAR_FIRST, YEAR_LAST = 1899, 2025
T_HOLD_ISLAND = 72.467    # end of 2025: hold on the whole island
T_ZOOM_IN = 74.467
T_HOLD_CLOSE = 80.467
T_PAN = 82.467
T_HOLD_PAN = 88.500
T_ZOOM_OUT = 89.500
T_LAST_HOLD = 95.500
T_CLOSING = 98.500
T_END = 102.500
PAN_EMPTY = (84.3, 85.3)  # the nearly empty stretch of the pan (a mountain park)
PAN_PEAK = (86.5, 87.5)   # the dense city centre
T_CODA_LAST = 101.5       # the coda's last note begins by then
T_LAST_OFF = 102.3        # and every note is off by then
MAX_LENGTH = 102.4

VALUES = paths.VALUES
PEG = paths.OUT / "music"                 # the output folder
DOCS = PEG                                # (a second copy was once kept elsewhere; here both are the same folder)
STEM = "vehicles_long_record_backing_"
PPQ, FIXED_BPM = 480, 120
VMIN, VMAX = 30, 115

# the level: piecewise linear in log10(value); the last knot is set to the largest value of the file
LEVEL_KNOTS = [(0.0, 0.00), (4.0, 0.30), (5.0, 0.55), (None, 1.00)]
STAGE_CUTS = [0.10, 0.22, 0.34, 0.47, 0.60, 0.74, 0.96]      # level -> stage 1 … 8
MOTION_CUTS = [0.004, 0.017, 0.045]                           # change of level over four years -> motion 0 … 3
ACT_FLOOR = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 1, 7: 1, 8: 2}  # the full textures never go quite still
PLUS_CUT = 0.87                                               # within stage 7 and above: one more element from this level (« 7+ »)
RELAX_VEL = 7                                                 # after the peak year: this much softer


def fr(t):
    """A time of the timeline on the frame grid (they are given to the millisecond)."""
    return round(t * FPS) / FPS


assert abs(fr(T_END_OF_1899) + YEAR_S * (YEAR_LAST - YEAR_FIRST) - fr(T_HOLD_ISLAND)) < 1e-6, "end of 2025 is not the hold"

# key, label of the marker, start, nominal bpm, rule for the number of beats
SECTIONS = [
    ("intro", "Opening card", T_OPEN, 112, "x4"),
    ("first", "THE FIRST AUTOMOBILE (hold)", T_FIRST_AUTO, 80, "x4"),
    ("years", "1900: the years, one beat a year", T_END_OF_1899, 60 / YEAR_S, "years"),
    ("hold_island", "End of 2025: hold on the island", T_HOLD_ISLAND, 120, ""),
    ("zoom_in", "Zoom in", T_ZOOM_IN, 120, ""),
    ("hold_close", "Hold on the close view", T_HOLD_CLOSE, 120, ""),
    ("pan", "Pan", T_PAN, 120, ""),
    ("hold_pan", "Hold after the pan", T_HOLD_PAN, 120, ""),
    ("zoom_out", "Zoom out", T_ZOOM_OUT, 120, ""),
    ("last_hold", "Last hold on the island", T_LAST_HOLD, 80, ""),
    ("closing", "Closing card", T_CLOSING, 60, ""),
]
EXTRA_MARKS = [("1899 begins (empty map)", T_1899), ("The years run (picture leaves the hold)", T_YEARS_RUN)]
# what the checks look for: marker text -> the timeline constant as given
TIMELINE = [(lab, t) for _, lab, t, _, _ in SECTIONS if lab != "1900: the years, one beat a year"] + EXTRA_MARKS


# ------------------------------------------------------------------ MIDI helpers (vlq, meta, track: copied from the model)
def vlq(n):
    b = [n & 0x7F]; n >>= 7
    while n:
        b.append(0x80 | (n & 0x7F)); n >>= 7
    return bytes(reversed(b))


def meta(kind, data):
    return b"\xff" + bytes([kind]) + vlq(len(data)) + data


def track(events):
    order = lambda b: 0 if b[:1] == b"\xff" else 1 if b[0] & 0xF0 == 0x80 else 3 if b[0] & 0xF0 == 0x90 else 2
    events = sorted(events, key=lambda e: (e[0], order(e[1])))
    out, last = b"", 0
    for t, b in events:
        out += vlq(t - last) + b; last = t
    out += vlq(0) + meta(0x2F, b"")
    return b"MTrk" + struct.pack(">I", len(out)) + out


class Plan:
    """Sections on the cuts (after the model's plan()): the cut sets the number of beats, the tempo follows."""

    def __init__(self):
        tick, s, last_nb = 0, 0.0, None
        self.S, self.order, self.bars = {}, [], []
        self.cond = [(0, meta(0x03, b"Conductor"))]
        self.marks = []
        for i, (key, label, t0, bpm, rule) in enumerate(SECTIONS):
            t1 = SECTIONS[i + 1][2] if i + 1 < len(SECTIONS) else T_END
            d = fr(t1) - fr(t0)
            if rule == "years":
                beats = YEAR_LAST - YEAR_FIRST
                assert abs(d - beats * YEAR_S) < 1e-6
            elif rule == "x4":                               # whole bars, so that the next section opens on a downbeat of 4/4
                beats = 4 * max(1, round(d * bpm / 240))
            else:
                beats = max(1, round(d * bpm / 60))
            us = round(d / beats * 1e6)
            self.cond.append((tick, meta(0x51, struct.pack(">I", us)[1:])))
            self.marks.append((tick, label))
            full, rem = divmod(beats, 4)
            bars, t = [], tick
            for nb in [4] * full + ([rem] if rem else []):
                if nb != last_nb:
                    self.cond.append((t, meta(0x58, bytes([nb, 2, 24, 8])))); last_nb = nb
                bars.append((t, nb)); self.bars.append((t, nb, key)); t += nb * PPQ
            self.S[key] = {"key": key, "label": label, "t0": tick, "t1": t, "bars": bars, "s0": s, "us": us,
                           "bpm": 60e6 / us, "beats": beats, "nominal": fr(t0)}
            self.order.append(key)
            s += beats * us / 1e6; tick = t
        self.end_tick, self.end_s = tick, s
        for label, tm in EXTRA_MARKS:
            self.marks.append((self.tick(fr(tm)), label))
        Y = self.S["years"]
        for y in range(1920, YEAR_LAST + 1, 20):
            self.marks.append((Y["t0"] + (y - YEAR_FIRST - 1) * PPQ, str(y)))
        self.cond += [(t, meta(0x06, lab.encode())) for t, lab in self.marks]

    def sec(self, tick):
        for k in reversed(self.order):
            p = self.S[k]
            if tick >= p["t0"]:
                return p["s0"] + (tick - p["t0"]) / PPQ * p["us"] / 1e6
        return 0.0

    def tick(self, sec):
        for k in reversed(self.order):
            p = self.S[k]
            if sec >= p["s0"] - 1e-9:
                return p["t0"] + round((sec - p["s0"]) / (p["us"] / 1e6) * PPQ)
        return 0

    def barbeat(self, tick):
        for n in range(len(self.bars) - 1, -1, -1):
            if tick >= self.bars[n][0]:
                return n + 1, 1 + (tick - self.bars[n][0]) / PPQ
        return 1, 1.0

    def year_tick(self, y):
        """The beat on which year y begins (the end of year y − 1), y from 1900."""
        return self.S["years"]["t0"] + (y - YEAR_FIRST - 1) * PPQ


class Trk:
    def __init__(self, name, ch, program, vol, lo, hi, logic="", header_pc=True):
        self.name, self.ch, self.program, self.vol, self.lo, self.hi, self.logic = name, ch, program, vol, lo, hi, logic
        self.header_pc = header_pc                           # False: the program change is sent where the track first plays
        self.notes, self.raw, self.fixed, self.clamped = [], [], 0, 0

    def n(self, t, d, p, v):
        """A note (after the model's note()): tick, length in ticks, pitch, velocity (kept within VMIN … VMAX)."""
        assert self.ch == 9 or self.lo <= p <= self.hi, (self.name, p, self.lo, self.hi)
        v2 = max(VMIN, min(VMAX, int(round(v))))
        self.clamped += v2 != int(round(v))
        self.notes.append([int(t), max(int(d), 10), int(p), v2])

    def cc(self, t, num, val):
        self.raw.append((int(t), bytes([0xB0 | self.ch, num, max(0, min(127, int(round(val))))])))

    def pc(self, t, program):
        self.raw.append((int(t), bytes([0xC0 | self.ch, program])))

    def events(self):
        """Track name, program and volume (after the model's prog()), then the notes, none overlapping itself."""
        self.notes.sort(key=lambda x: (x[2], x[0]))
        keep = []
        for nt in self.notes:
            if keep and keep[-1][2] == nt[2] and keep[-1][0] + keep[-1][1] > nt[0] - 2:
                self.fixed += 1
                if nt[0] - keep[-1][0] < 12:                 # the same pitch at the same moment: keep the louder
                    keep[-1][3] = max(keep[-1][3], nt[3]); keep[-1][1] = max(keep[-1][1], nt[1]); continue
                keep[-1][1] = nt[0] - keep[-1][0] - 2
            keep.append(nt)
        self.notes = keep
        ev = [(0, meta(0x03, self.name.encode())), (0, bytes([0xB0 | self.ch, 7, self.vol]))]
        if self.header_pc:
            ev.insert(1, (0, bytes([0xC0 | self.ch, self.program])))
        for t, d, p, v in self.notes:
            ev.append((t, bytes([0x90 | self.ch, p, v]))); ev.append((t + d, bytes([0x80 | self.ch, p, 0])))
        return ev + self.raw


def write_smf(out, P, tracks):
    """The file with its tempo map, and the time-exact copy at FIXED_BPM (after the model's write_smf())."""
    lists = [P.cond] + [t.events() for t in tracks]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(b"MThd" + struct.pack(">IHHH", 6, 1, len(lists), PPQ) + b"".join(track(list(l)) for l in lists))
    const = []
    for k, l in enumerate(lists):
        ev = [(round(P.sec(t) * FIXED_BPM / 60 * PPQ), b) for t, b in l if b[:2] not in (b"\xff\x51", b"\xff\x58")]
        if k == 0:
            ev = [(0, meta(0x51, struct.pack(">I", round(60e6 / FIXED_BPM))[1:])), (0, meta(0x58, bytes([4, 2, 24, 8])))] + ev
        const.append(ev)
    fixed = Path(str(out).replace(".mid", "_fixed.mid"))
    fixed.write_bytes(b"MThd" + struct.pack(">IHHH", 6, 1, len(const), PPQ) + b"".join(track(l) for l in const))
    return out, fixed


# ------------------------------------------------------------------ the data: level, stage, motion
class Levels:
    def __init__(self):
        rows = list(csv.DictReader(VALUES.open()))
        self.value = {int(r["year"]): float(r["value"]) for r in rows}
        assert sorted(self.value) == list(range(YEAR_FIRST, YEAR_LAST + 1)), "the file does not hold every year"
        self.peak = max(self.value, key=self.value.get)
        top = math.log10(self.value[self.peak])
        self.knots = [(top if x is None else x, y) for x, y in LEVEL_KNOTS]
        self.I = {y: self.level(v) for y, v in self.value.items()}

    def level(self, v):
        x = math.log10(max(v, 1.0)); k = self.knots
        for (x0, y0), (x1, y1) in zip(k, k[1:]):
            if x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return k[-1][1]

    def rel(self, y):
        return -RELAX_VEL if y > self.peak else 0


def year_bars(P, LV):
    out, y = [], YEAR_FIRST + 1
    bars = P.S["years"]["bars"]
    for j, (t, nb) in enumerate(bars):
        ys = list(range(y, y + nb)); y += nb
        Ib = sum(LV.I[k] for k in ys) / nb
        G = (LV.I[ys[-1]] - LV.I[ys[0] - 1]) * 4 / nb
        stage = 1 + sum(Ib >= c for c in STAGE_CUTS)
        motion = sum(G >= c for c in MOTION_CUTS)
        out.append({"j": j, "t": t, "nb": nb, "ys": ys, "I": Ib, "G": G, "stage": stage, "motion": motion,
                    "act": max(motion, ACT_FLOOR[stage]), "plus": Ib >= PLUS_CUT, "last": j == len(bars) - 1})
    return out


def pan_beats(P):
    """The beats of the pan with an intensity q read from the picture's timing: the residential blocks, the empty
    stretch (PAN_EMPTY), the dense centre (PAN_PEAK), the river."""
    k = [(fr(T_PAN), 0.55), (PAN_EMPTY[0] - 0.4, 0.50), (PAN_EMPTY[0], 0.10), (PAN_EMPTY[1], 0.10),
         (PAN_PEAK[0], 1.00), (PAN_PEAK[1], 1.00), (fr(T_HOLD_PAN), 0.60)]

    def q(t):
        for (x0, y0), (x1, y1) in zip(k, k[1:]):
            if t <= x1:
                return y0 + (y1 - y0) * max(0.0, t - x0) / (x1 - x0)
        return k[-1][1]
    S, out = P.S["pan"], []
    n = len(S["bars"])
    for i, (t, nb) in enumerate(S["bars"]):
        for b in range(nb):
            tk = t + b * PPQ
            qq = q(P.sec(tk + PPQ // 2))
            out.append({"t": tk, "q": qq, "low": qq < 0.15, "bar": i, "nbars": n, "beat": b, "k": len(out)})
    for i, e in enumerate(out):                              # the length of a run of low beats, on its first beat
        e["run"] = 0
        if e["low"] and (i == 0 or not out[i - 1]["low"]):
            j = i
            while j < len(out) and out[j]["low"]:
                j += 1
            e["run"] = j - i
    return out


# ------------------------------------------------------------------ harmony helpers
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
MINOR_SCALE = [0, 2, 3, 5, 7, 8, 10]
MAJOR_SCALE = [0, 2, 4, 5, 7, 9, 11]
MLOOP = [(0, "m"), (8, "M"), (3, "M"), (10, "M"), (7, "m")]      # i VI III VII v, one bar each: a phrase of 20 years
MEL = [(7, 12), (12, 15), (10, 7), (14, 17), (14, 10)]          # the tune's two half notes per bar, above the tonic


def nname(p):
    return f"{NAMES[p % 12]}{p // 12 - 1}"


def chord(tonic, rel, qual):
    r = (tonic + rel) % 12
    third = (r + (3 if qual == "m" else 4)) % 12
    return {"r": r, "third": third, "fifth": (r + 7) % 12, "pcs": {r, third, (r + 7) % 12}, "qual": qual}


def place(pc, lo, hi):
    """The lowest pitch of that pitch class from lo up."""
    p = lo + (pc - lo) % 12
    assert p <= hi, (pc, lo, hi)
    return p


def near(pcs, target, lo, hi):
    pcs = pcs if isinstance(pcs, (set, list, tuple)) else {pcs}
    return min((p for p in range(lo, hi + 1) if p % 12 in pcs), key=lambda p: (abs(p - target), p))


def step(pcs, p, up):
    q = p + (1 if up else -1)
    while q % 12 not in pcs:
        q += 1 if up else -1
    return q


def scale_above(tonic, scale, p, n):
    """n scale steps above p, from the top down (a line that falls by step onto p)."""
    out, q = [], p
    while len(out) < n:
        q += 1
        if (q - tonic) % 12 in scale:
            out.append(q)
    return out[::-1]


def tune(ch, idx, tonic, nb, quarters, shift, lo, hi):
    a = near(ch["pcs"], 60 + tonic + MEL[idx][0], lo, hi) + shift
    b = near(ch["pcs"], 60 + tonic + MEL[idx][1], lo, hi) + shift
    if nb < 4:
        return [(0, nb, a)]
    if not quarters:
        return [(0, 2, a), (2, 2, b)]
    return [(0, 1, a), (1, 1, step(ch["pcs"], a, True)), (2, 1, b), (3, 1, step(ch["pcs"], b, False))]


def frac_times(P, n):
    """n moments evenly spaced from the closing card's start to T_CODA_LAST, as ticks."""
    a, b = fr(T_CLOSING), T_CODA_LAST
    return [P.tick(a + (b - a) * i / (n - 1)) for i in range(n)]


def third_of(i, n):
    """Which third of a section bar i of n lies in (0, 1, 2); a one-bar section is all last third."""
    return 2 if n == 1 else min(2, int(3 * i / n)) if n >= 3 else (0 if i == 0 else 2)


# ================================================================== 1. strings (D minor, the last chord D major)
def strings(P, LV):
    D = 2
    vn1 = Trk("Violins I", 0, 48, 96, 55, 96, "Studio Strings › Violins 1")
    vn2 = Trk("Violins II", 1, 48, 92, 55, 88, "Studio Strings › Violins 2")
    vla = Trk("Violas", 2, 48, 92, 48, 81, "Studio Strings › Violas")
    vc = Trk("Cellos", 3, 48, 96, 36, 69, "Studio Strings › Cellos")
    cb = Trk("Double basses", 4, 48, 100, 28, 55, "Studio Strings › Basses")
    pz = Trk("Pizzicato (cellos)", 5, 45, 96, 36, 72, "Studio Strings › Cellos, pizzicato articulation")
    hp = Trk("Harp", 6, 46, 92, 36, 91, "Orchestral › Harp")
    solo = Trk("Solo violin", 7, 40, 96, 55, 96, "Studio Strings › solo Violin")
    I, T = LV.I, None

    def tutti(t, d, ch, lvl, top=0, basses=True, firsts=True, tone="r"):
        if basses:
            cb.n(t, d, place(ch["r"], 28, 39), 36 + 54 * lvl)
        vc.n(t, d, place(ch["r"], 40, 51), 36 + 54 * lvl)
        vla.n(t, d, near(ch["third"], 57, 50, 64), 34 + 52 * lvl)
        vn2.n(t, d, near(ch["fifth"], 65, 60, 72), 34 + 52 * lvl)
        if firsts:
            vn1.n(t, d, near(ch[tone] if tone != "pcs" else ch["pcs"], 74, 67, 81) + top, 38 + 56 * lvl)

    # opening card: the key, then space
    S = P.S["intro"]; ib = S["bars"]
    for i, (t, nb) in enumerate(ib[:-1]):
        ch = chord(D, 0, "m") if i % 2 == 0 else chord(D, 5, "m")
        d = nb * PPQ - (20 if i < len(ib) - 2 else PPQ // 2)
        vc.n(t, d, place(D, 40, 51), 46); vla.n(t, d, near(ch["fifth"] if i % 2 == 0 else ch["third"], 57, 50, 64), 42)
        vn2.n(t, d, near(ch["third"] if i % 2 == 0 else ch["r"], 65, 60, 72), 40)
    t, nb = ib[-1]
    cb.n(t, nb * PPQ // 2 - 40, place(D, 28, 39), 40)        # a low D for half a bar, then nothing
    # the first automobile: one harp note
    S = P.S["first"]
    hp.n(S["t0"], S["t1"] - S["t0"] - 60, 74, 98)
    # the years
    for B in year_bars(P, LV):
        t, nb, s, a, ys = B["t"], B["nb"], B["stage"], B["act"], B["ys"]
        idx = B["j"] % 5
        ch = chord(D, 7, "M") if B["last"] else chord(D, *MLOOP[idx])
        third_iv = 3 if ch["qual"] == "m" else 4
        lv = lambda beat: I[ys[min(int(beat), nb - 1)]]
        rl = lambda beat: LV.rel(ys[min(int(beat), nb - 1)])
        # pizzicato: the single line everything grows from
        rate = "pulse" if s == 1 else "quarter" if s == 2 else [None, "half", "quarter", "eighth"][a]
        if s >= 7 and rate == "eighth":
            rate = "quarter"                                 # the harp has the eighths by then
        b0 = place(ch["r"], 36, 47)
        if rate == "pulse":                                  # one note a year, on the root
            seq = [(k, b0) for k in range(4)]
        elif rate == "half":
            seq = [(0, b0), (2, b0 + 7)]
        elif rate == "quarter":
            seq = [(k, p) for k, p in enumerate([b0, b0 + 7, b0 + 12, b0 + 7])]
        elif rate == "eighth":
            seq = [(k / 2, p) for k, p in enumerate([b0, b0 + 7, b0 + 12, b0 + 12 + third_iv, b0 + 19, b0 + 12 + third_iv, b0 + 12, b0 + 7])]
        else:
            seq = []
        for beat, p in seq:
            if beat < nb:
                pz.n(t + beat * PPQ, 200, p, 44 + 50 * lv(beat) + rl(beat) + (5 if beat == 0 else 0))
        if s >= 3:                                           # cellos
            cp = place(ch["r"], 40, 51)
            parts = [(0, nb, cp)] if a <= 1 or nb < 4 else [(0, 2, cp), (2, 2, cp + 7)]
            for beat, ln, p in parts:
                vc.n(t + beat * PPQ, ln * PPQ - 20, p, 36 + 52 * lv(beat) + rl(beat))
        if s >= 4:                                           # basses and violas
            bp = place(ch["r"], 28, 39)
            parts = [(k, 1, bp) for k in range(nb)] if B["plus"] and a >= 2 else [(0, nb, bp)]
            for beat, ln, p in parts:
                cb.n(t + beat * PPQ, ln * PPQ - (60 if ln == 1 else 20), p, 38 + 54 * lv(beat) + rl(beat))
            th = near(ch["third"], 57, 50, 64); fi = near(ch["fifth"], th + 3, 48, 69)
            if a == 0 or nb < 4:
                parts = [(0, nb, th)]
            elif a == 1 and s < 7:
                parts = [(0, 2, th), (2, 2, fi)]
            elif s < 7 or a == 1:
                parts = [(k, 1, th if k % 2 == 0 else fi) for k in range(nb)]
            else:
                parts = [(k / 2, 0.5, th if k % 2 == 0 else fi) for k in range(2 * nb)]
            for beat, ln, p in parts:
                vla.n(t + beat * PPQ, ln * PPQ - 20, p, 34 + 50 * lv(beat) + rl(beat))
        if s >= 5:                                           # second violins
            f2 = near(ch["fifth"], 65, 60, 72); r2 = near(ch["r"], f2 + 3, 60, 76)
            parts = [(0, nb, f2)] if a <= 1 or nb < 4 else [(0, 2, f2), (2, 2, r2)]
            for beat, ln, p in parts:
                vn2.n(t + beat * PPQ, ln * PPQ - 20, p, 34 + 52 * lv(beat) + rl(beat))
        if s >= 6:                                           # first violins: the tune, an octave higher at the top stage until the peak
            for beat, ln, p in tune(ch, idx, D, nb, a == 3 or s == 8, 0, 64, 81):
                top = 12 if s == 8 and ys[min(int(beat), nb - 1)] <= LV.peak else 0
                vn1.n(t + beat * PPQ, ln * PPQ - 20, p + top, 42 + 56 * lv(beat) + rl(beat))
        if s >= 7:                                           # harp
            h = place(ch["r"], 48, 59)
            arp = [h, h + third_iv, h + 7, h + 12, h + 12 + third_iv, h + 19, h + 12 + third_iv, h + 12]
            parts = [(k / 2, arp[k % 8]) for k in range(2 * nb)] if a >= 2 else [(k, [h, h + 7, h + 12, h + 7][k % 4]) for k in range(nb)]
            for beat, p in parts:
                hp.n(t + beat * PPQ, 220, p, 40 + 46 * lv(beat) + rl(beat))
    # the peak: an accent on the beat that ends the peak year
    tp = P.year_tick(LV.peak + 1)
    for p in (50, 62, 74, 86):
        hp.n(tp, PPQ, p, 104)
    # end of 2025: the full texture sustains
    S = P.S["hold_island"]; tonic = chord(D, 0, "m"); end_lvl = I[YEAR_LAST]
    tutti(S["t0"], S["t1"] - S["t0"] - 20, tonic, end_lvl * 0.92, tone="fifth")
    # zoom in: thin out to one line
    S = P.S["zoom_in"]; n = len(S["bars"]); hold_note = 69
    for i, (t, nb) in enumerate(S["bars"]):
        th = third_of(i, n); d = nb * PPQ - 20
        if th == 0:
            tutti(t, d, chord(D, 8, "M"), 0.62 - 0.1 * i, basses=False, tone="third")
        elif th == 1:
            ch = chord(D, 5, "m")
            vla.n(t, d, near(ch["third"], 57, 50, 64), 46); vn2.n(t, d, near(ch["r"], 65, 60, 72), 44)
            solo.n(t, d, near(ch["fifth"], 74, 67, 81), 58)
        else:
            for k, p in enumerate(scale_above(D, MINOR_SCALE, hold_note, nb)):
                solo.n(t + k * PPQ, PPQ - 15, p, 60 - 4 * k)
    # hold: that line alone
    S = P.S["hold_close"]
    solo.n(S["t0"], S["t1"] - S["t0"] - 40, hold_note, 48)
    # pan: a flowing line; almost nothing over the empty stretch; a swell for the centre
    pb = pan_beats(P); loop = [chord(D, 0, "m"), chord(D, 8, "M"), chord(D, 10, "M")]
    wave = lambda ch: [p for p in range(62, 82) if p % 12 in ch["pcs"]]
    pos, up = 2, True
    for e in pb:
        ch = loop[third_of(e["bar"], e["nbars"])]; t, q = e["t"], e["q"]; w = wave(ch)
        if e["low"]:
            if e["run"]:
                solo.n(t, e["run"] * PPQ - 30, near(ch["fifth"], 69, 62, 76), 34)
            continue
        for h in range(2):
            pos = max(0, min(len(w) - 1, pos))
            solo.n(t + h * PPQ // 2, PPQ // 2 - 12, w[pos], 40 + 58 * q + (4 if h == 0 else 0))
            if q >= 0.75:
                vn1.n(t + h * PPQ // 2, PPQ // 2 - 12, w[pos] + 12, 36 + 56 * q)
            if pos >= len(w) - 1:
                up = False
            if pos <= 0:
                up = True
            pos += 1 if up else -1
        if q >= 0.4:
            b0 = place(ch["r"], 36, 47)
            pz.n(t, 200, b0 if e["beat"] % 2 == 0 else b0 + 7, 40 + 50 * q)
        if q >= 0.75:
            cb.n(t, PPQ - 20, place(ch["r"], 28, 39), 40 + 50 * q); vc.n(t, PPQ - 20, place(ch["r"], 40, 51), 40 + 50 * q)
            vla.n(t, PPQ - 20, near(ch["third"], 57, 50, 64), 36 + 50 * q); vn2.n(t, PPQ - 20, near(ch["fifth"], 65, 60, 72), 36 + 50 * q)
    # hold: a suspended chord (A, D, E)
    S = P.S["hold_pan"]; d = S["t1"] - S["t0"] - 30
    vc.n(S["t0"], d, 45, 50); vla.n(S["t0"], d, 62, 46); vn2.n(S["t0"], d, 64, 46); vn1.n(S["t0"], d, 69, 48)
    # zoom out: the full texture returns, in half notes with rising velocities
    S = P.S["zoom_out"]; n = len(S["bars"]); seq = [chord(D, 8, "M"), chord(D, 10, "M"), chord(D, 7, "M")]
    total = sum(nb for _, nb in S["bars"]); done = 0
    for i, (t, nb) in enumerate(S["bars"]):
        th = third_of(i, n); ch = seq[th]
        for b in range(0, nb, 2):
            ln = min(2, nb - b); lvl = 0.5 + 0.5 * (done + b) / total
            tutti(t + b * PPQ, ln * PPQ - 20, ch, lvl, top=12 if th == 2 else 0, basses=th >= 1, firsts=th >= 1,
                  tone="third" if th < 2 else "fifth")
        if th == 2:
            h = place(ch["r"], 48, 59); arp = [h, h + 4, h + 7, h + 12, h + 16, h + 19, h + 16, h + 12]
            for k in range(2 * nb):
                hp.n(t + k * PPQ // 2, 220, arp[k % 8], 70 + 3 * k)
        done += nb
    # last hold: D major, ringing
    S = P.S["last_hold"]; d = S["t1"] - S["t0"] - 30; ch = chord(D, 0, "M")
    tutti(S["t0"], d, ch, 1.0, top=12, tone="r")
    for p in (38, 50, 62, 66, 69, 74):
        hp.n(S["t0"], 2 * PPQ, p, 96)
    # closing card: four harp notes over a held cello D
    S = P.S["closing"]; ct = frac_times(P, 4)
    for k, p in enumerate((57, 62, 66, 74)):
        hp.n(ct[k], (P.tick(T_LAST_OFF - 0.03) - ct[k]) if k == 3 else (ct[k + 1] - ct[k] - 20), p, 52 - 4 * k)
    vc.n(S["t0"], P.tick(T_LAST_OFF - 0.1) - S["t0"], 50, 40)
    notes = {
        "key": "D minor (i VI III VII v, one bar each, a phrase of five bars for twenty years); the last chord D major",
        "accent": ("Harp", 74),
        "cc": "none",
        "sections": {
            "intro": "Cellos, violas and second violins hold D minor, then G minor over a D; the last bar has only a low D in the basses for its first half, then silence.",
            "first": "ONE harp note (D5), ringing alone for the hold.",
            "years": "Stage 1 one pizzicato note a year on the root; 2 a pizzicato line in quarters; 3 cellos sustained; 4 basses and violas; 5 second violins; 6 first violins with the tune in half notes; 7 harp arpeggios, violas in eighths; 7+ basses pulsing in quarters; 8 the tune an octave higher and in quarters. Motion 0 (the 1930s and the war): held chords only, no pizzicato. A harp chord marks the end of the peak year; after it everything is a little softer and the tune comes down an octave.",
            "hold_island": "The full ensemble holds D minor.",
            "zoom_in": "Bar 1 B flat major without the basses; bar 2 violas and second violins with the solo violin entering on a held note; bar 3 the solo violin alone, falling by step.",
            "hold_close": "The solo violin alone holds A4.",
            "pan": "The solo violin in flowing eighths over a pizzicato bass; over the empty stretch one soft held note and nothing else; for the centre the first violins double it an octave higher over all the strings.",
            "hold_pan": "A suspended chord (A, D, E) in cellos, violas and violins.",
            "zoom_out": "B flat, C, A major in half notes with rising velocities: cellos, violas, second violins; then basses and first violins; then the harp and the first violins an octave higher.",
            "last_hold": "D major, full, with a harp chord; it rings for the hold.",
            "closing": "Four quiet harp notes (A3, D4, F sharp 4, D5) over a held cello D.",
        },
    }
    return [vn1, vn2, vla, vc, cb, pz, hp, solo], notes


# ================================================================== 2. jazz quartet (F major)
PC = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
# quality -> (bass third / fifth / seventh, rootless voicing above the root): the model's table
QUAL = {"maj9": ((4, 7, 11), (4, 7, 11, 14)), "69": ((4, 7, 9), (4, 9, 14, 19)), "9": ((4, 7, 10), (4, 10, 14, 19)),
        "13": ((4, 7, 10), (10, 14, 16, 21)), "7b9": ((4, 7, 10), (4, 10, 13, 19)), "m9": ((3, 7, 10), (3, 7, 10, 14)),
        "m7b5": ((3, 6, 10), (3, 6, 10, 15)), "7sus": ((5, 7, 10), (5, 10, 14, 19))}
JLOOP = [("F", "maj9"), ("D", "m9"), ("Bb", "maj9"), ("G", "m9"), ("C", "13")]    # I vi IV ii V


def jazz(P, LV):
    piano = Trk("Piano", 0, 0, 92, 36, 96, "Steinway Grand Piano")
    bass = Trk("Upright bass", 1, 32, 104, 28, 60, "Upright Studio Bass")
    brush = Trk("Drums (brushes)", 9, 40, 80, 0, 127, "Drum Kit Designer › Brooklyn, brushes; or Drummer › Jazz")
    stick = Trk("Drums (sticks)", 9, 0, 88, 0, 127, "Drum Kit Designer › Blue Ridge or Brooklyn, sticks", header_pc=False)
    sax = Trk("Tenor saxophone", 2, 66, 96, 44, 76, "Studio Horns › Tenor Sax")
    I = LV.I
    sw = PPQ * 2 // 3                                        # the swung « and »: two-thirds of the beat (triplet timing)
    kit = {"cur": "brush"}

    def dr(which, t, p, v):
        trk = brush if which == "brush" else stick
        if kit["cur"] != which:                              # both are on channel 10: the kit changes with the track
            trk.pc(t, trk.program); kit["cur"] = which
        trk.n(t, 60, p, v)

    def cvoice(c):
        r = PC[c[0]]; tones, voicing = QUAL[c[1]]
        broot = 36 + r; broot -= 12 if broot > 43 else 0
        low = 52 + ((r + voicing[0]) - 52) % 12
        return r, tones, broot, [low - voicing[0] + v for v in voicing]

    def jbar(t, nb, c, nxt, lvl, bmode=None, pmode=None, dmode=None, hmode=None, k="brush", parity=0, rel=0):
        r, tones, broot, ch = cvoice(c)
        nroot = cvoice(nxt)[2]
        third, fifth, seventh = (broot + x for x in tones)
        g = 40 * lvl + rel
        if bmode == "one":
            bass.n(t, nb * PPQ - 60, broot, 50 + g)
        elif bmode == "two":
            bass.n(t, (2 * PPQ if nb >= 2 else PPQ) - 60, broot, 52 + g)
            if nb >= 3:
                bass.n(t + 2 * PPQ, (nb - 2) * PPQ - 60, fifth if nb == 4 else broot, 46 + g)
        elif bmode == "walk":                                # root, third, fifth, a chromatic step into the next chord
            approach = nroot + (1 if nroot < broot + 6 else -1)
            walk = ([broot, third, fifth][:nb - 1] + [approach]) if nb > 1 else [broot]
            for b, p in enumerate(walk):
                bass.n(t + b * PPQ, PPQ - 50, p, (54 if b == 0 else 48) + g)
        if pmode == "held":
            for p in ch:
                piano.n(t, nb * PPQ - 30, p, 36 + g)
        elif pmode in ("charleston", "busy"):                # 1 and the « and » of 2; busy adds the « and » of 3 and 4
            hits = [(0, PPQ - 60, 4), (PPQ + sw, PPQ // 3 - 5, -2)]
            if pmode == "busy":
                hits += [(2 * PPQ + sw, PPQ // 3 - 5, 0), (3 * PPQ, PPQ // 2, 2)]
            for off, d, dv in hits:
                if off < nb * PPQ:
                    for p in ch:
                        piano.n(t + off, d, p, 36 + g + dv)
        if dmode == "hat":
            for b in range(1, nb, 2):
                dr(k, t + b * PPQ, 44, 34 + 0.5 * g)
        elif dmode == "brush":                               # the model's brushes
            for b in range(nb):
                dr("brush", t + b * PPQ, 51, 32 + 0.5 * g + (6 if b % 2 else 0))
                if b % 2 == 1:
                    dr("brush", t + b * PPQ + sw, 51, 30 + 0.4 * g)
                    dr("brush", t + b * PPQ, 44, 34)
                    dr("brush", t + b * PPQ + sw, 38, 30)
            dr("brush", t, 36, 30)
        elif dmode in ("quarters", "sticks", "full"):        # the ride: quarters, or with its skip note on 2 and 4
            for b in range(nb):
                dr("stick", t + b * PPQ, 51, 40 + g + (8 if b % 2 else 0))
                if b % 2 == 1:
                    dr("stick", t + b * PPQ, 44, 44 + 0.5 * g)
                    if dmode != "quarters":
                        dr("stick", t + b * PPQ + sw, 51, 34 + g)
            if dmode != "quarters":
                dr("stick", t, 36, 34 + 0.4 * g)
            if dmode == "full" and nb == 4:
                dr("stick", t + 3 * PPQ + sw, 38, 44 + g)
                if parity:
                    dr("stick", t + PPQ + sw, 38, 36 + g)
        hv = sorted(58 + ((r + iv) - 58) % 12 for iv in QUAL[c[1]][1])
        if hmode == "long" or (hmode == "riff" and nb < 4):
            sax.n(t, nb * PPQ - 40, 58 + ((r + QUAL[c[1]][1][0]) - 58) % 12, 44 + g)
        elif hmode == "riff":
            if parity == 0:
                riff = [(sw, PPQ // 3 - 10, hv[1]), (PPQ, sw - 20, hv[2]), (2 * PPQ + sw, PPQ + PPQ // 3 - 40, hv[3])]
            else:
                riff = [(0, PPQ - 60, hv[3]), (PPQ + sw, PPQ // 3 - 10, hv[2]), (2 * PPQ, 2 * PPQ - 60, hv[0])]
            for off, d, p in riff:
                sax.n(t + off, d, p, 52 + g)

    # opening card
    S = P.S["intro"]; ib = S["bars"]
    for i, (t, nb) in enumerate(ib[:-1]):
        c = ("F", "maj9") if i % 2 == 0 else ("C", "13")
        r, tones, broot, ch = cvoice(c)
        d = nb * PPQ - (30 if i < len(ib) - 2 else PPQ // 2)
        for k2, p in enumerate(ch):
            piano.n(t + k2 * 40, d - k2 * 40, p, 46)
        bass.n(t, d, broot, 52)
    t, nb = ib[-1]
    bass.n(t, nb * PPQ // 2 - 40, 29, 46)                    # a low F for half a bar, then nothing
    # the first automobile: one piano note
    S = P.S["first"]
    piano.n(S["t0"], S["t1"] - S["t0"] - 60, 84, 98)
    # the years
    YB = year_bars(P, LV)
    for B in YB:
        t, nb, s, a = B["t"], B["nb"], B["stage"], B["act"]
        c = ("C", "13") if B["last"] else JLOOP[B["j"] % 5]
        nxt = ("F", "maj9") if B["last"] else (("C", "13") if B["j"] + 1 < len(YB) and YB[B["j"] + 1]["last"] else JLOOP[(B["j"] + 1) % 5])
        k = "brush" if s <= 5 else "stick"
        bm = "one" if s == 1 else "two" if s <= 4 else "walk"
        pm = None if s <= 3 else "charleston" if s <= 6 else "busy"
        dm = None if s <= 2 else "brush" if s <= 5 else "sticks" if s <= 7 else "full"
        hm = None if s <= 6 else "riff"
        if s == 7 and not B["plus"] and B["j"] % 2 == 1 and a < 3:
            hm = None                                        # at stage 7 the horn answers every other bar
        if a == 0 and s >= 3:                                # static: everything holds
            bm = {"walk": "two", "two": "one"}.get(bm, bm); pm = "held" if pm else None
            dm = "hat" if dm == "brush" else "quarters" if dm else None; hm = "long" if s >= 7 else None
        elif a == 1 and s >= 3:
            bm = "two" if bm == "walk" and s < 7 else bm; pm = "charleston" if pm else None; hm = "long" if s >= 7 else None
        jbar(t, nb, c, nxt, B["I"], bm, pm, dm, hm, k, B["j"] % 2, LV.rel(B["ys"][0]))
    tp = P.year_tick(LV.peak + 1)                            # the peak: a crash on the beat that ends the peak year
    dr("stick", tp, 49, 100); dr("stick", tp, 36, 84)
    end_lvl = I[YEAR_LAST]
    # end of 2025: the band sustains
    S = P.S["hold_island"]
    for i, (t, nb) in enumerate(S["bars"]):
        jbar(t, nb, ("F", "maj9"), ("Bb", "maj9"), end_lvl * 0.9, "one", "held", "quarters", "long")
    # zoom in: down to the horn alone
    S = P.S["zoom_in"]; n = len(S["bars"]); hold_note = 69
    for i, (t, nb) in enumerate(S["bars"]):
        th = third_of(i, n)
        if th == 0:
            jbar(t, nb, ("Bb", "maj9"), ("G", "m9"), 0.6 - 0.1 * i, "two", "held", "hat", "long", "brush")
        elif th == 1:
            jbar(t, nb, ("G", "m9"), ("C", "13"), 0.45, "two", None, None, "long")
        else:
            for k2, p in enumerate(scale_above(5, MAJOR_SCALE, hold_note, nb)):
                sax.n(t + k2 * PPQ, PPQ - 20, p, 62 - 4 * k2)
    # hold: the horn alone
    S = P.S["hold_close"]
    sax.n(S["t0"], S["t1"] - S["t0"] - 40, hold_note, 50)
    # pan: bass and horn in duo, a walking line; the bass alone, one note, over the empty stretch; the band for the centre
    pb = pan_beats(P); loop = [("F", "maj9"), ("Bb", "maj9"), ("C", "13")]
    pos, up = 1, True
    for e in pb:
        c = loop[third_of(e["bar"], e["nbars"])]; t, q = e["t"], e["q"]
        r, tones, broot, ch = cvoice(c)
        if e["low"]:
            if e["run"]:
                bass.n(t, e["run"] * PPQ - 40, broot, 36)
            continue
        nxt_e = pb[e["k"] + 1] if e["k"] + 1 < len(pb) else None
        nroot = cvoice(loop[third_of(nxt_e["bar"], nxt_e["nbars"])])[2] if nxt_e else cvoice(("C", "7sus"))[2]
        walk = [broot, broot + tones[0], broot + tones[1], nroot + (1 if nroot < broot + 6 else -1)][e["beat"] % 4]
        bass.n(t, PPQ - 50, walk, 46 + 44 * q)
        w = [p for p in range(58, 75) if (p - r) % 12 in {iv % 12 for iv in QUAL[c[1]][1]} | {0}]
        for h, off in enumerate((0, sw) if q >= 0.4 else (0,)):
            pos = max(0, min(len(w) - 1, pos))
            sax.n(t + off, (sw - 15 if h == 0 else PPQ - sw - 15) if q >= 0.4 else PPQ - 30, w[pos], 42 + 54 * q + (4 if h == 0 else 0))
            if pos >= len(w) - 1:
                up = False
            if pos <= 0:
                up = True
            pos += 1 if up else -1
        if q >= 0.55:
            dr("stick", t, 51, 36 + 44 * q)
            if e["beat"] % 2 == 1:
                dr("stick", t, 44, 40 + 20 * q); dr("stick", t + sw, 51, 30 + 40 * q)
        if q >= 0.7:
            for p in ch:
                piano.n(t + (0 if e["beat"] % 2 == 0 else sw), PPQ // 3 - 10, p, 36 + 44 * q)
    # hold: a suspended chord
    S = P.S["hold_pan"]; d = S["t1"] - S["t0"] - 30
    r, tones, broot, ch = cvoice(("C", "7sus"))
    for p in ch:
        piano.n(S["t0"], d, p, 46)
    bass.n(S["t0"], d, broot, 48)
    # zoom out: the band returns
    S = P.S["zoom_out"]; n = len(S["bars"]); seq = [("D", "m9"), ("G", "m9"), ("C", "13")]
    for i, (t, nb) in enumerate(S["bars"]):
        th = third_of(i, n); nxt = seq[third_of(i + 1, n)] if i + 1 < n else ("F", "69")
        lvl = 0.6 + 0.4 * (i + 1) / n
        jbar(t, nb, seq[th], nxt, lvl, "walk", "charleston" if th == 0 else "busy", "sticks" if th < 2 else "full",
             None if th == 0 else "riff", "stick", i % 2)
    # last hold: F 6/9, ringing
    S = P.S["last_hold"]; d = S["t1"] - S["t0"] - 30
    r, tones, broot, ch = cvoice(("F", "69"))
    for k2, p in enumerate(ch):
        piano.n(S["t0"] + k2 * 40, d - k2 * 40, p, 92)
    bass.n(S["t0"], d, 29, 96); sax.n(S["t0"], d * 2 // 3, 72, 92)
    dr("stick", S["t0"], 49, 96); dr("stick", S["t0"], 36, 90)
    # closing card: four quiet piano notes, a bass note under the last
    ct = frac_times(P, 4)
    for k2, p in enumerate((60, 65, 69, 77)):
        piano.n(ct[k2], (P.tick(T_LAST_OFF - 0.03) - ct[k2]) if k2 == 3 else (ct[k2 + 1] - ct[k2] - 20), p, 54 - 4 * k2)
    bass.n(ct[3], P.tick(T_LAST_OFF - 0.1) - ct[3], 41, 42)
    notes = {
        "key": "F major (F maj9, D m9, B flat maj9, G m9, C 13, one bar each: a phrase of five bars for twenty years); the last chord F 6/9",
        "accent": ("Piano", 84),
        "cc": "none. A program change on channel 10 at each change between the two drum tracks (brush kit 40, standard kit 0), for General MIDI players only.",
        "sections": {
            "intro": "Piano (rolled F maj9, then C 13) over a held bass; the last bar has only a low F in the bass for its first half, then silence.",
            "first": "ONE piano note (C6), ringing alone for the hold.",
            "years": "Stage 1 the bass alone, one note a bar; 2 a two-feel; 3 brushes; 4 piano, Charleston comping; 5 walking bass; 6 sticks, the ride cymbal with its skip note; 7 busier comping and tenor riffs every other bar; 7+ riffs every bar; 8 snare accents. Motion 1 at stages 7 and 8 (the plateau): the tenor holds long notes, the comping goes back to the Charleston figure. Swing eighths are written as triplet timing (the « and » at two-thirds of the beat). Motion 0 (the 1930s and the war): held piano chords, the bass in two, only the hi-hat on 2 and 4. A crash marks the end of the peak year; after it everything is a little softer.",
            "hold_island": "The band sustains F maj9: held piano and tenor, one bass note, the ride in quarters.",
            "zoom_in": "Bar 1 held piano, bass in two, hi-hat with brushes, tenor held; bar 2 bass and tenor in duo; bar 3 the tenor alone, falling by step.",
            "hold_close": "The tenor alone holds A4.",
            "pan": "Bass and tenor in duo: a walking bass, the tenor in swung eighths; over the empty stretch one soft bass note and nothing else; for the centre the ride and piano stabs join.",
            "hold_pan": "C7 sus in the piano over a bass C.",
            "zoom_out": "D m9, G m9, C 13 with walking bass and the ride; riffs from the second bar; snare accents in the third.",
            "last_hold": "F 6/9: rolled piano chord, low F in the bass, tenor on C, a crash; it rings for the hold.",
            "closing": "Four quiet piano notes (C4, F4, A4, F5), a bass F under the last.",
        },
    }
    return [piano, bass, brush, stick, sax], notes


# ================================================================== 3. synthesizers (C minor, the last chord an open fifth)
def synth(P, LV):
    C = 0
    sub = Trk("Sub bass", 0, 38, 104, 24, 48, "Alchemy or ES2 › sub bass")
    arp = Trk("Arpeggio (sequence)", 1, 80, 88, 48, 96, "Retro Synth › plucked or square sequence (no arpeggiator: the notes are written)")
    pad = Trk("Pad", 2, 89, 84, 36, 84, "Alchemy › warm analog pad")
    lead = Trk("Lead", 3, 81, 88, 55, 96, "Retro Synth › saw lead")
    ping = Trk("Ping (bell)", 4, 98, 92, 60, 108, "Alchemy › glassy bell, or Sculpture")
    drums = Trk("Electronic drums", 9, 24, 96, 0, 127, "Drum Machine Designer › an 808 or 909 kit (kick 36, snare 38, clap 39, hats 42 and 46, crash 49)")
    I = LV.I
    KICK, SNARE, CLAP, HAT, OHAT, CRASH = 36, 38, 39, 42, 46, 49

    def bright(t, lvl):                                      # CC 74 (brightness) on pad and arpeggio: a filter-like build
        for trk in (pad, arp):
            trk.cc(t, 74, 20 + 100 * lvl)

    def padchord(t, d, ch, v, sus=False):
        b = place(ch["r"], 48, 59)
        for p in ((b, b + 5, b + 7) if sus else (b, b + 7, near(ch["third"], b + 14, 55, 76))):
            pad.n(t, d, p, v)

    def arpseq(ch, wide):
        b = place(ch["r"], 48, 59); th = 3 if ch["qual"] == "m" else 4
        up = [b, b + 7, b + 12, b + 12 + th, b + 19] + ([b + 24, b + 24 + th, b + 31] if wide else [])
        return up + up[-2:0:-1]

    def arpbar(t, nb, ch, rate, vel, wide=False, accent=8):
        seq = arpseq(ch, wide); stepl = PPQ // (1, 2, 4)[rate]
        for k in range(nb * (1, 2, 4)[rate]):
            arp.n(t + k * stepl, int(stepl * 0.8), seq[k % len(seq)], vel(k * stepl / PPQ) + (accent if (k * stepl) % PPQ == 0 else 0))

    # opening card
    S = P.S["intro"]; ib = S["bars"]; tonic = chord(C, 0, "m")
    for i, (t, nb) in enumerate(ib[:-1]):
        d = nb * PPQ - (20 if i < len(ib) - 2 else PPQ // 2)
        padchord(t, d, tonic if i % 2 == 0 else chord(C, 8, "M"), 44 + 4 * i); sub.n(t, d, 36, 60)
        bright(t, 0.1 + 0.2 * i / max(1, len(ib) - 1))
    t, nb = ib[-1]
    sub.n(t, nb * PPQ // 2 - 40, 36, 52)                     # the drone for half a bar, then nothing
    # the first automobile: a low hit and a high ping
    S = P.S["first"]
    sub.n(S["t0"], PPQ, 24, 108); ping.n(S["t0"], S["t1"] - S["t0"] - 60, 96, 96)
    # the years
    for B in year_bars(P, LV):
        t, nb, s, a, ys = B["t"], B["nb"], B["stage"], B["act"], B["ys"]
        idx = B["j"] % 5
        ch = chord(C, 7, "M") if B["last"] else chord(C, *MLOOP[idx])
        lv = lambda beat: I[ys[min(int(beat), nb - 1)]]
        rl = lambda beat: LV.rel(ys[min(int(beat), nb - 1)])
        post = ys[0] > LV.peak
        for b in range(nb):
            bright(t + b * PPQ, lv(b))
        rate = max(0, [0, 0, 0, 1, 1, 2, 2, 2][s - 1] - (1 if a == 0 else 0)) + (1 if a == 3 and s in (4, 5) else 0)
        if s == 1:                                           # one pulse a year, on the root
            for b in range(nb):
                arp.n(t + b * PPQ, int(PPQ * 0.6), place(ch["r"], 48, 59), 42 + 50 * lv(b))
        else:
            arpbar(t, nb, ch, rate, lambda beat: 40 + 50 * lv(beat) + rl(beat), wide=s == 8 and not post)
        if s >= 2:                                           # sub bass: whole notes, then a pulse
            bp = place(ch["r"], 24, 35)
            parts = [(k, 1, bp) for k in range(nb)] if s >= 6 and a >= 1 else [(0, nb, bp)]
            for beat, ln, p in parts:
                sub.n(t + beat * PPQ, ln * PPQ - (80 if ln == 1 else 20), p, 58 + 36 * lv(beat) + rl(beat))
        if s >= 3:                                           # kick: half time, then four on the floor
            four = s >= 5 and a >= 1
            for b in range(nb):
                if four or b % 2 == 0:
                    drums.n(t + b * PPQ, 60, KICK, 68 + 32 * lv(b) + rl(b))
        if s >= 4:
            padchord(t, nb * PPQ - 20, ch, 36 + 40 * B["I"] + rl(0))
        if s >= 5 and (a >= 2 or s >= 6):                    # clap on 2 and 4; hats in eighths, then sixteenths
            for b in range(1, nb, 2):
                drums.n(t + b * PPQ, 60, CLAP, 58 + 32 * lv(b) + rl(b))
            div = 4 if s >= 7 and a >= 2 else 2
            for k in range(nb * div):
                tk = t + k * PPQ // div; on = (k * PPQ // div) % PPQ == 0
                if B["plus"] and not post and (k * PPQ // div) % PPQ == PPQ // 2:
                    drums.n(tk, 100, OHAT, 46 + 30 * lv(k / div))
                else:
                    drums.n(tk, 50, HAT, (40 if on else 32) + 30 * lv(k / div) + rl(k / div))
        if s >= 7:                                           # lead: the tune, an octave higher at the top stage until the peak
            for beat, ln, p in tune(ch, idx, C, nb, s == 8 and a >= 2, 0, 62, 79):
                top = 12 if s == 8 and ys[min(int(beat), nb - 1)] <= LV.peak else 0
                lead.n(t + beat * PPQ, ln * PPQ - 20, p + top, 48 + 50 * lv(beat) + rl(beat))
    tp = P.year_tick(LV.peak + 1)                            # the peak
    drums.n(tp, 120, CRASH, 106)
    end_lvl = I[YEAR_LAST]
    # end of 2025: the full texture sustains
    S = P.S["hold_island"]; d = S["t1"] - S["t0"] - 20
    padchord(S["t0"], d, tonic, 36 + 40 * end_lvl); sub.n(S["t0"], d, 24, 88); lead.n(S["t0"], d, 79, 86)
    bright(S["t0"], end_lvl)
    for t, nb in S["bars"]:
        arpbar(t, nb, tonic, 2, lambda beat: 80)
        for b in range(nb):
            drums.n(t + b * PPQ, 60, KICK, 92)
    # zoom in: the drums drop out, the arpeggio slows to single notes
    S = P.S["zoom_in"]; n = len(S["bars"]); hold_note = 79
    total = sum(nb for _, nb in S["bars"]); done = 0
    for i, (t, nb) in enumerate(S["bars"]):
        th = third_of(i, n)
        for b in range(nb):
            bright(t + b * PPQ, end_lvl * (1 - (done + b) / total) * 0.9 + 0.1)
        if th == 0:
            ch = chord(C, 8, "M"); arpbar(t, nb, ch, 1, lambda beat: 70 - 3 * beat, accent=4)
            padchord(t, nb * PPQ - 20, ch, 60); sub.n(t, nb * PPQ - 20, place(ch["r"], 24, 35), 70)
        elif th == 1:
            ch = chord(C, 5, "m"); arpbar(t, nb, ch, 0, lambda beat: 58 - 3 * beat, accent=0)
            padchord(t, nb * PPQ - 20, ch, 44)
        else:
            for k, p in enumerate(scale_above(C, MINOR_SCALE, hold_note, nb)):
                ping.n(t + k * PPQ, PPQ - 20, p, 66 - 4 * k)
        done += nb
    # hold: one note alone
    S = P.S["hold_close"]
    ping.n(S["t0"], S["t1"] - S["t0"] - 40, hold_note, 54)
    # pan: the sequence flows; a faint drone alone over the empty stretch; drums and lead for the centre
    pb = pan_beats(P); loop = [chord(C, 0, "m"), chord(C, 8, "M"), chord(C, 10, "M")]
    step_k = 0
    for i, e in enumerate(pb):
        ch = loop[third_of(e["bar"], e["nbars"])]; t, q = e["t"], e["q"]
        bright(t, q)
        if e["low"]:
            if e["run"]:
                sub.n(t, e["run"] * PPQ - 40, place(ch["r"], 36, 47), 40)
            continue
        seq = arpseq(ch, q >= 0.75); div = 4 if q >= 0.75 else 2
        for h in range(div):
            arp.n(t + h * PPQ // div, int(PPQ // div * 0.8), seq[step_k % len(seq)], 40 + 56 * q + (6 if h == 0 else 0)); step_k += 1
        if i == 0 or pb[i - 1]["low"] or pb[i - 1]["bar"] != e["bar"]:      # the pad: one chord for each run of beats in a bar
            j = i
            while j < len(pb) and not pb[j]["low"] and pb[j]["bar"] == e["bar"]:
                j += 1
            padchord(t, (j - i) * PPQ - 20, ch, 38 + 40 * max(x["q"] for x in pb[i:j]))
        if q >= 0.55:
            drums.n(t, 60, KICK, 60 + 40 * q); sub.n(t, PPQ - 80, place(ch["r"], 24, 35), 56 + 40 * q)
        if q >= 0.75:
            for h in range(2):
                drums.n(t + h * PPQ // 2, 50, HAT, 44 + 30 * q)
            if e["beat"] % 2 == 1:
                drums.n(t, 60, CLAP, 56 + 36 * q)
            lead.n(t, PPQ - 20, near(ch["pcs"], 72 + 2 * (e["k"] % 4), 62, 84), 50 + 46 * q)
    # hold: a suspended chord
    S = P.S["hold_pan"]
    padchord(S["t0"], S["t1"] - S["t0"] - 30, chord(C, 7, "M"), 54, sus=True); bright(S["t0"], 0.4)
    # zoom out: everything returns in stages
    S = P.S["zoom_out"]; n = len(S["bars"]); seq3 = [chord(C, 8, "M"), chord(C, 10, "M"), chord(C, 7, "M")]
    total = sum(nb for _, nb in S["bars"]); done = 0
    for i, (t, nb) in enumerate(S["bars"]):
        th = third_of(i, n); ch = seq3[th]
        lvl = lambda beat: 0.5 + 0.5 * (done + beat) / total
        for b in range(nb):
            bright(t + b * PPQ, lvl(b))
        arpbar(t, nb, ch, 1 if th == 0 else 2, lambda beat: 44 + 56 * lvl(beat), wide=th == 2)
        padchord(t, nb * PPQ - 20, ch, 40 + 50 * lvl(0)); sub.n(t, nb * PPQ - 20, place(ch["r"], 24, 35), 60 + 40 * lvl(0))
        for b in range(nb):
            if th >= 1 or b % 2 == 0:
                drums.n(t + b * PPQ, 60, KICK, 66 + 40 * lvl(b))
            if th >= 1:
                for h in range(2):
                    drums.n(t + b * PPQ + h * PPQ // 2, 50, HAT, 40 + 36 * lvl(b))
            if th == 2 and b % 2 == 1 and b < nb - 2:
                drums.n(t + b * PPQ, 60, CLAP, 60 + 40 * lvl(b))
        if th == 2:                                          # a snare roll over the last two beats, and the lead rising
            for k in range(8):
                drums.n(t + (nb - 2) * PPQ + k * PPQ // 4, 50, SNARE, 60 + 6 * k)
            pcs = sorted(p for p in range(67, 92) if p % 12 in ch["pcs"])
            for b in range(nb):
                lead.n(t + b * PPQ, PPQ - 20, pcs[min(b + 1, len(pcs) - 1)], 70 + 10 * b)
        elif th == 1:
            lead.n(t, nb * PPQ - 20, near(ch["fifth"], 77, 62, 84), 72)
        done += nb
    # last hold: an open fifth on C, a hit, ringing
    S = P.S["last_hold"]; d = S["t1"] - S["t0"] - 30
    for p in (48, 55, 60, 67):
        pad.n(S["t0"], d, p, 96)
    sub.n(S["t0"], d, 24, 110); lead.n(S["t0"], d, 84, 100); ping.n(S["t0"], d, 96, 96)
    drums.n(S["t0"], 60, KICK, 112); drums.n(S["t0"], 200, CRASH, 108); bright(S["t0"], 1.0)
    # closing card: four pings over a faint pad
    S = P.S["closing"]; ct = frac_times(P, 4)
    for k, p in enumerate((72, 75, 79, 84)):
        ping.n(ct[k], (P.tick(T_LAST_OFF - 0.03) - ct[k]) if k == 3 else (ct[k + 1] - ct[k] - 20), p, 56 - 4 * k)
    d = P.tick(T_LAST_OFF - 0.1) - S["t0"]
    pad.n(S["t0"], d, 48, 40); pad.n(S["t0"], d, 55, 38); bright(S["t0"], 0.2)
    notes = {
        "key": "C minor (i VI III VII v, one bar each, a phrase of five bars for twenty years); the last chord an open fifth on C",
        "accent": ("Sub bass", 24, "Ping (bell)", 96),
        "cc": "CC 74 (brightness, often mapped to filter cutoff) on the Pad and Arpeggio tracks: one value a beat, 20 + 100 × level in the years (about 22 in 1900, 120 at the peak), falling through the zoom in, following the picture in the pan, rising through the zoom out. Map it to the cutoff of the two instruments, or delete it: nothing depends on it.",
        "sections": {
            "intro": "A pad on C minor, then A flat, over a sub drone; the last bar has only the drone for its first half, then silence.",
            "first": "A single low hit (sub bass C1) with a high ping (C7), which rings alone for the hold.",
            "years": "Stage 1 one pulse a year on the root; 2 the sequence in quarter notes over a sub bass; 3 kick on 1 and 3; 4 the sequence in eighths (sixteenths while the count climbs fastest), the pad; 5 four on the floor, and with motion 2 or more clap on 2 and 4 and hats in eighths; 6 the sequence in sixteenths, the sub pulsing; 7 the lead with the tune, hats in sixteenths (eighths at motion 1); 7+ open hats on the off-beats; 8 the sequence over two octaves, the tune an octave higher. Motion 0 (the 1930s and the war): the sequence one rate slower, kick on 1 and 3 only, no clap or hats. A crash marks the end of the peak year; after it everything is a little softer, the lead comes down an octave and the open hats stop.",
            "hold_island": "Pad, sub and lead hold C minor; the sequence and the kick keep going.",
            "zoom_in": "No drums. Bar 1 the sequence in eighths over pad and sub; bar 2 in quarter notes over a softer pad; bar 3 single bell notes, falling by step. Brightness falls throughout.",
            "hold_close": "One bell note (G5) alone.",
            "pan": "The sequence in eighths over the pad; over the empty stretch a faint drone and nothing else; for the centre sixteenths, kick, hats, clap and the lead.",
            "hold_pan": "A suspended pad chord (G, C, D).",
            "zoom_out": "A flat, B flat, G major: sequence in eighths with a half-time kick; then sixteenths, four on the floor and hats; then clap, a snare roll over the last two beats and the lead rising.",
            "last_hold": "An open fifth on C in pad, sub and lead, with kick, crash and a ping; it rings for the hold.",
            "closing": "Four quiet bell notes (C5, E flat 5, G5, C6) over a faint pad.",
        },
    }
    return [sub, arp, pad, lead, ping, drums], notes


# ================================================================== checks, from the bytes
def parse(path):
    """A minimal reader of a Standard MIDI File: per track, (tick, kind, a, b, text) events; and seconds for a tick."""
    data = Path(path).read_bytes()
    assert data[:4] == b"MThd"
    hlen, fmt, ntr, ppq = struct.unpack(">IHHH", data[4:14])
    pos, tracks, tempos = 8 + hlen, [], []
    for _ in range(ntr):
        assert data[pos:pos + 4] == b"MTrk"
        ln = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        p, end, tick, status, ev = pos + 8, pos + 8 + ln, 0, None, []

        def rv():
            nonlocal p
            v = 0
            while True:
                c = data[p]; p += 1; v = (v << 7) | (c & 0x7F)
                if not c & 0x80:
                    return v
        while p < end:
            tick += rv()
            c = data[p]
            if c == 0xFF:
                kind = data[p + 1]; p += 2; n = rv(); body = data[p:p + n]; p += n
                if kind == 0x51:
                    tempos.append((tick, int.from_bytes(body, "big")))
                ev.append((tick, "meta", kind, 0, body))
                continue
            if c in (0xF0, 0xF7):
                p += 1; n = rv(); p += n; continue
            if c & 0x80:
                status = c; p += 1
            hi = status & 0xF0
            if hi in (0xC0, 0xD0):
                a, b = data[p], 0; p += 1
            else:
                a, b = data[p], data[p + 1]; p += 2
            kind = {0x80: "off", 0x90: "on", 0xB0: "cc", 0xC0: "pc"}.get(hi, "other")
            if kind == "on" and b == 0:
                kind = "off"
            ev.append((tick, kind, a, b, status & 0x0F))
        assert ev and ev[-1][1:3] == ("meta", 0x2F), "no end of track"
        tracks.append(ev); pos = end
    tempos.sort()
    assert tempos and tempos[0][0] == 0

    def sec(tick):
        s, last_t, us = 0.0, 0, tempos[0][1]
        for t, u in tempos:
            if t >= tick:
                break
            s += (t - last_t) / ppq * us / 1e6; last_t, us = t, u
        return s + (tick - last_t) / ppq * us / 1e6
    return {"ppq": ppq, "tracks": tracks, "sec": sec, "tempos": tempos}


def notes_of(F):
    """Per track: name, channel and the notes (on seconds, off seconds, pitch, velocity), with the pairing checked."""
    out = []
    for ev in F["tracks"]:
        name = next((e[4].decode() for e in ev if e[1] == "meta" and e[2] == 0x03), "")
        open_, notes, chans = {}, [], set()
        for tick, kind, a, b, x in ev:
            if kind == "on":
                assert (x, a) not in open_, f"{name}: overlapping notes on pitch {a} at tick {tick}"
                open_[(x, a)] = (tick, b); chans.add(x)
            elif kind == "off":
                assert (x, a) in open_, f"{name}: a note-off without its note-on, pitch {a} at tick {tick}"
                t0, v = open_.pop((x, a))
                assert tick > t0
                notes.append((F["sec"](t0), F["sec"](tick), a, v))
        assert not open_, f"{name}: note-on without note-off: {open_}"
        out.append({"name": name, "notes": sorted(notes), "chans": chans, "ev": ev})
    return out


def verify(style, path, fixed, LV, info, log):
    F = parse(path); N = notes_of(F)
    say = lambda s: (log.append(s), print(s))
    say(f"\n== {style}: {path.name}  ({path.stat().st_size} bytes; fixed copy {fixed.stat().st_size} bytes)")
    assert F["ppq"] == PPQ
    assert not any(e[1] == "meta" and e[2] == 0x54 for ev in F["tracks"] for e in ev), "an SMPTE offset event"
    say("  PPQ 480; no SMPTE offset event: ok")
    marks = {e[4].decode(): F["sec"](e[0]) for e in F["tracks"][0] if e[1] == "meta" and e[2] == 0x06}
    for lab, t in TIMELINE:
        dt = (marks[lab] - t) * 1000
        assert abs(dt) <= 1.0, (lab, marks[lab], t)
        say(f"  marker {t:8.3f} s  {lab:42s} at {marks[lab]:9.4f} s ({dt:+.2f} ms): ok")
    t1900 = marks["1900: the years, one beat a year"]
    assert T_YEARS_RUN - 0.001 <= t1900 <= T_YEARS_RUN + 1 / FPS + 0.001
    say(f"  bar line of 1900 at {t1900:.4f} s = the end of 1899 (9.4667), {1000 * (t1900 - T_YEARS_RUN):.1f} ms after the picture leaves the hold (one frame = 33.3 ms): ok")
    # year ends: the beats of the years section, from the tempo map
    for y in (1900, 1950, 2000, 2025):
        tick = PPQ * (info["years_t0_beats"] + (y - YEAR_FIRST))
        want = T_END_OF_1899 + YEAR_S * (y - YEAR_FIRST)
        got = F["sec"](tick)
        assert abs(got - want) <= 0.002, (y, got, want)
        say(f"  end of {y}: beat at {got:.4f} s, wanted {want:.4f} ({1000 * (got - want):+.2f} ms): ok")
    # the accent
    acc = info["accent"]
    for name, pitch in zip(acc[::2], acc[1::2]):
        tr = next(x for x in N if x["name"] == name)
        hit = [n for n in tr["notes"] if n[2] == pitch and abs(n[0] - T_FIRST_AUTO) <= 0.001]
        assert len(hit) == 1, (name, pitch)
        say(f"  accent: {name} {nname(pitch)} note-on at {hit[0][0]:.4f} s ({1000 * (hit[0][0] - T_FIRST_AUTO):+.2f} ms), off at {hit[0][1]:.3f} s: ok")
    allnotes = [(n, x["name"]) for x in N for n in x["notes"]]
    before = [n for n, _ in allnotes if n[0] < T_FIRST_AUTO - 0.001]
    silence = T_FIRST_AUTO - max(n[1] for n in before)
    assert silence >= 0.8 and not [n for n in before if n[0] > T_FIRST_AUTO - 1.0]
    inhold = [n for n, _ in allnotes if T_FIRST_AUTO + 0.001 < n[0] < fr(T_END_OF_1899) - 0.001]
    assert not inhold
    say(f"  silence before the accent: {silence:.2f} s (last note-off at {T_FIRST_AUTO - silence:.2f} s); no other note-on during the hold: ok")
    last_off = max(n[1] for n, _ in allnotes); last_on = max(n[0] for n, _ in allnotes)
    last_ev = max(F["sec"](ev[-1][0]) for ev in F["tracks"])
    assert last_off <= T_LAST_OFF + 0.001 and last_ev <= MAX_LENGTH and last_on <= T_CODA_LAST + 0.001
    say(f"  last note-on {last_on:.3f} s (limit {T_CODA_LAST}); last note-off {last_off:.3f} s (limit {T_LAST_OFF}); file ends at {last_ev:.3f} s (limit {MAX_LENGTH}): ok")
    vs = [n[3] for n, _ in allnotes]
    assert min(vs) >= VMIN and max(vs) <= VMAX
    say(f"  velocities {min(vs)} to {max(vs)} (limits {VMIN} to {VMAX}): ok;  every note-on has its note-off, no overlapping same-pitch notes on a channel: ok")
    # across tracks that share a channel (the two drum tracks)
    bych = {}
    for x in N:
        for c in x["chans"]:
            bych.setdefault(c, []).extend(x["notes"])
    for c, lst in bych.items():
        lst = sorted(lst, key=lambda n: (n[2], n[0]))
        for a, b in zip(lst, lst[1:]):
            assert not (a[2] == b[2] and a[1] > b[0] + 1e-9), ("overlap across tracks on channel", c + 1, a, b)
    say("  the same, across the tracks that share a channel: ok")
    say("  track                      ch  GM   notes  lowest  highest  mean velocity")
    for x, trk in zip(N[1:], info["tracks"]):
        assert x["name"] == trk.name and x["notes"], x["name"]
        ps = [n[2] for n in x["notes"]]
        if trk.ch != 9:
            assert trk.lo <= min(ps) and max(ps) <= trk.hi
        pcs = [e[2] for e in x["ev"] if e[1] == "pc"]
        say(f"  {x['name']:26s} {trk.ch + 1:2d}  {pcs[0]:3d}  {len(ps):5d}  {nname(min(ps)):>4s} {min(ps):3d}  {nname(max(ps)):>4s} {max(ps):3d}  {sum(n[3] for n in x['notes']) / len(ps):6.1f}")
    # the fixed-tempo copy
    G = parse(fixed); M = notes_of(G)
    assert len(G["tempos"]) == 1 and G["tempos"][0][1] == round(60e6 / FIXED_BPM)
    worst = 0.0
    for x, y in zip(N, M):
        assert x["name"] == y["name"] and len(x["notes"]) == len(y["notes"]), x["name"]
        for a, b in zip(x["notes"], y["notes"]):
            assert a[2:] == b[2:], (x["name"], a, b)
            worst = max(worst, abs(a[0] - b[0]), abs(a[1] - b[1]))
    gm = {e[4].decode(): G["sec"](e[0]) for e in G["tracks"][0] if e[1] == "meta" and e[2] == 0x06}
    worst_m = max(abs(gm[k] - marks[k]) for k in marks)
    assert worst <= 0.002 and worst_m <= 0.002
    say(f"  fixed copy at {FIXED_BPM} bpm: the same {sum(len(x['notes']) for x in N)} notes; largest difference in time {1000 * worst:.2f} ms (notes), {1000 * worst_m:.2f} ms (markers): ok")
    # what the years sound like, decade by decade, from the bytes
    rows = []
    for d0 in range(1900, YEAR_LAST + 1, 10):
        ys = [y for y in range(d0, d0 + 10) if y <= YEAR_LAST]
        a = T_END_OF_1899 + YEAR_S * (ys[0] - 1 - YEAR_FIRST); b = T_END_OF_1899 + YEAR_S * (ys[-1] - YEAR_FIRST)
        inw = [(n, nm) for n, nm in allnotes if a - 0.0005 <= n[0] < b - 0.0005]
        voices = 0
        for y in ys:
            y0 = T_END_OF_1899 + YEAR_S * (y - 1 - YEAR_FIRST)
            voices += len({nm for n, nm in allnotes if n[0] < y0 + YEAR_S - 0.001 and n[1] > y0 + 0.001})
        rows.append((f"{d0}s", sum(LV.value[y] for y in ys) / len(ys), sum(LV.I[y] for y in ys) / len(ys),
                     voices / len(ys), len(inw) / len(ys), sum(n[3] for n, _ in inw) / max(1, len(inw))))
    say("  decade   mean value   level  tracks sounding  notes per beat  mean velocity")
    for r in rows:
        say(f"  {r[0]:6s} {r[1]:11,.0f}   {r[2]:5.3f}  {r[3]:15.1f}  {r[4]:14.2f}  {r[5]:13.1f}")
    return rows, last_off


# ================================================================== cue sheet
def cue_sheet(P, LV, built, stamp):
    L = []
    w = L.append
    w("# Cue sheet: backing tracks for the long-record video\n")
    w(f"Generated {stamp} by `scripts/music/backing_tracks.py`. Three alternative tracks in three styles, "
      "paced to the same timeline; nothing here was listened to (the files were written and checked by program).\n")
    w("## Import into Logic\n")
    w("1. Project at 30 fps, bar 1 at 00:00:00:00 (the video's first frame).\n"
      "2. Drag `vehicles_long_record_backing_<style>.mid` in at bar 1. Accept **Import Tempo** for the first file only: "
      "the three styles share one tempo map, so the other two can be dragged into the same project (as alternatives, muted in turn) without importing it again.\n"
      "3. Each instrument is on its own track with a name and a General MIDI program; replace each with your own instrument (suggestions below). Drums are on channel 10.\n"
      "4. Create Track Stack › Summing Stack for one music fader per style.\n"
      "5. If the tempo import goes wrong: use the `_fixed.mid` copy in a project at a constant 120 bpm. Its notes fall at the same times (to the millisecond); its bar lines mean nothing.\n"
      "6. The files carry a marker at each section of the video and at 1920, 1940 … 2020; there is no SMPTE offset event.\n")
    w("## Timeline, tempo map and bar numbers (the same for the three styles)\n")
    w("| time (s) | frame | bar.beat | section | beats | bars | tempo (bpm) |")
    w("|---:|---:|---|---|---:|---|---:|")
    rows = []
    for k in P.order:
        S = P.S[k]
        sizes = [nb for _, nb in S["bars"]]
        desc = f"{len(sizes)} × 4/4" if set(sizes) == {4} else " + ".join(f"{nb}/4" for nb in sizes) if len(sizes) <= 3 else f"{sizes.count(4)} × 4/4 + {sizes[-1]}/4"
        rows.append((S["t0"], S["label"], S["beats"], desc, f"{S['bpm']:.3f}"))
    for lab, tm in EXTRA_MARKS:
        rows.append((P.tick(fr(tm)), lab, "", "(marker)", ""))
    for t, lab, beats, desc, bpm in sorted(rows):
        bar, beat = P.barbeat(t)
        w(f"| {P.sec(t):.3f} | {P.sec(t) * FPS:.1f} | {bar}.{beat:.2f} | {lab} | {beats} | {desc} | {bpm} |")
    w(f"| {T_END:.3f} | {T_END * FPS:.0f} | | End of the video (no event) | | | |\n")
    Y = P.S["years"]
    w(f"The years: one beat is one year. Bar {P.barbeat(Y['t0'])[0]} beat 1 is the END of 1899 ({fr(T_END_OF_1899):.4f} s), one frame after the picture leaves the hold "
      f"({fr(T_YEARS_RUN):.4f} s), so that every beat falls on a year end: {T_END_OF_1899} + {YEAR_S} × (y − {YEAR_FIRST}). "
      "Phrases of five bars are twenty years:\n")
    w("| years | bar.beat | time (s) |")
    w("|---|---|---:|")
    for y in list(range(1900, YEAR_LAST + 1, 20)) + [LV.peak + 1]:
        t = P.year_tick(y); bar, beat = P.barbeat(t)
        w(f"| {y} begins{' (the end of the peak year ' + str(LV.peak) + ': the accent)' if y == LV.peak + 1 else ''} | {bar}.{beat:.0f} | {P.sec(t):.3f} |")
    w("")
    w("## How the density follows the count\n")
    w(f"`island_values_by_year_1899-2025.csv` (127 years) → log10(value) → a level from 0 to 1, piecewise linear in log10 through "
      f"{', '.join(f'({x:.3f}, {y:.2f})' for x, y in LV.knots)} (the last knot is the largest value, {LV.value[LV.peak]:,.0f} in {LV.peak}). "
      f"The level of a bar (its four years' mean) gives the STAGE 1 to 8 (cuts {STAGE_CUTS}): which instruments play, and the register; the level of each year gives the velocities. "
      f"The change of the level over the bar gives the MOTION 0 to 3 (cuts {MOTION_CUTS}): the note density; stages 6 and 7 never fall below motion 1, stage 8 below 2; « 7+ » is stage 7 from level {PLUS_CUT} up, with one more element. "
      f"After the peak year everything is {RELAX_VEL} velocity steps softer.\n")
    w("| bar | years | mean value | level | stage | change | motion (used) |")
    w("|---:|---|---:|---:|---|---:|---|")
    b0 = P.barbeat(Y["t0"])[0]
    for B in year_bars(P, LV):
        w(f"| {b0 + B['j']} | {B['ys'][0]}–{B['ys'][-1]} | {sum(LV.value[y] for y in B['ys']) / B['nb']:,.0f} | {B['I']:.3f} | {B['stage']}{'+' if B['plus'] and B['stage'] == 7 else ''} | {B['G']:+.3f} | {B['motion']} ({B['act']}) |")
    w("")
    for style, (tracks, info, rows, last_off) in built.items():
        w(f"## Style: {style}\n")
        w(f"Key and harmony: {info['key']}.\n")
        w("| track | channel | GM program | suggested Logic instrument | notes |")
        w("|---|---:|---:|---|---:|")
        for t in tracks:
            w(f"| {t.name} | {t.ch + 1} | {t.program} | {t.logic} | {len(t.notes)} |")
        w("")
        w(f"Controllers: {info['cc']}\n")
        w("| section | what happens |")
        w("|---|---|")
        for k in P.order:
            w(f"| {P.S[k]['label']} | {info['sections'][k]} |")
        w("")
        w("Measured from the written file, decade by decade (tracks sounding = the mean, over the decade's years, of the number of tracks with a note sounding in the year):\n")
        w("| decade | mean value | level | tracks sounding | notes per beat | mean velocity |")
        w("|---|---:|---:|---:|---:|---:|")
        for r in rows:
            w(f"| {r[0]} | {r[1]:,.0f} | {r[2]:.3f} | {r[3]:.1f} | {r[4]:.2f} | {r[5]:.1f} |")
        w(f"\nLast note-off at {last_off:.3f} s.\n")
    return "\n".join(L) + "\n"


def main():
    stamp = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True).stdout.strip()
    P, LV = Plan(), Levels()
    log = []
    say = lambda s: (log.append(s), print(s))
    say(f"backing_tracks.py, {stamp}")
    say(f"values: {VALUES} ({len(LV.value)} years; peak {LV.value[LV.peak]:,.0f} in {LV.peak})")
    say("sections (start from the tempo map; nominal start on the frame grid):")
    for k in P.order:
        S = P.S[k]; bar, _ = P.barbeat(S["t0"])
        assert abs(S["s0"] - S["nominal"]) < 2e-5, (k, S["s0"], S["nominal"])
        say(f"  {S['s0']:9.4f} s  bar {bar:2d}  {S['label']:34s} {S['beats']:3d} beats in {len(S['bars']):2d} bars at {S['bpm']:8.3f} bpm")
    say(f"  {P.end_s:9.4f} s  end of the last bar (the video ends at {T_END})")
    say("the years, bar by bar: years, mean value, level, stage, change of level over the bar, motion (used)")
    for B in year_bars(P, LV):
        say(f"  bar {P.barbeat(B['t'])[0]:2d}  {B['ys'][0]}-{B['ys'][-1]}  {sum(LV.value[y] for y in B['ys']) / B['nb']:11,.0f}  {B['I']:.3f}  stage {B['stage']}{'+' if B['plus'] and B['stage'] == 7 else ' '}  {B['G']:+.3f}  motion {B['motion']} ({B['act']})")
    say("the pan, beat by beat: time, intensity, low")
    for e in pan_beats(P):
        say(f"  {P.sec(e['t']):7.3f} s  {e['q']:.2f}  {'LOW' if e['low'] else ''}")
    years_t0_beats = P.S["years"]["t0"] // PPQ
    built = {}
    for style, fn in (("strings", strings), ("jazz", jazz), ("synth", synth)):
        tracks, info = fn(P, LV)
        out, fixed = write_smf(PEG / f"{STEM}{style}.mid", P, tracks)
        fx = sum(t.fixed for t in tracks); cl = sum(t.clamped for t in tracks)
        info.update(tracks=tracks, years_t0_beats=years_t0_beats)
        rows, last_off = verify(style, out, fixed, LV, info, log)
        say(f"  notes shortened or merged to avoid an overlap of the same pitch: {fx}; velocities brought within the limits: {cl}")
        built[style] = (tracks, info, rows, last_off)
    cue = PEG / "cue_sheet.md"
    cue.write_text(cue_sheet(P, LV, built, stamp))
    (PEG / "checks.txt").write_text("\n".join(log) + "\n")
    print(f"\nwritten: {PEG} (six .mid, cue_sheet.md, checks.txt)")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
