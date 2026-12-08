#!/usr/bin/env python3
"""A « rainfall » MIDI track for the quiet opening years of the long-record video: one small note each time a dot is
added to the picture, from the first automobile (6.4333 s) to the end of 1914 (about 17.0 s). A SEPARATE file, to drag
into the Logic project beside the backing track; it rebuilds and overwrites nothing else.

The video is an illustration; an interpolated value is a model, not a count and never a forecast. The tracks published with the video
were written by rain_track_v12.py, which uses this module's rules and adds seven tracks by position; this
module's own main() writes the single-track files.

Tempo map: EXACTLY that of backing_tracks.py, by importing that module (its build runs only under `__main__`, so the
import builds nothing and writes no file; bytecode writing is switched off first) and using its `Plan`: same PPQ, same
section tempi, same time signatures. So the file dragged in at bar 1 WITHOUT importing tempo lands on the right
absolute times in a project that already holds that tempo map. A time-exact copy at 120 bpm (*_fixed.mid) is the
fallback for a project at a constant 120 bpm, and *_plain.mid is the tempo-mapped file with no program change at all.

No controller events anywhere; one program change at tick 0 (none in *_plain.mid); no markers; no SMPTE offset.

The dots: the file written by place_dots_v12.py, <VLR_CACHE>/dots_v12_final.parquet (x, y in metres, EPSG:32188; birth in data
time). Data time to video time, as the video draws it: frame n of the years (n = 0 at the first frame of 1899) has
data time 1899 + (n + 1) / 15; a dot appears on the first frame whose data time is at or after its birth; the frame's
video time is 6.0 + n / 30 for n <= 13 and 6.0 + (n + 89) / 30 after (frame 13, the first dot, is held 3 seconds).
The notes of one frame are spread evenly across its 1/30 s. Density is capped at CAP notes a second (a seeded random
subset of a frame's births is played); the last years thin out only as far as the cap does: fade by hand.

Pitch: the dot's position along the island's long axis (west end low, east end high), snapped to the C minor
pentatonic scale between C5 and C7 (the synth track's key).

In Logic: drag vehicles_long_record_rain.mid in at bar 1 and do NOT import its tempo; fade it out with automation.

Two variants are written by the one run, each as three files (tempo-mapped, _fixed, _plain):
  vehicles_long_record_rain*.mid        the capped variant above (CAP notes a second = 12 a year, reached in 1905);
  vehicles_long_record_rain_dense*.mid  notes in year y = min(births, round(12 × log2(1 + births / 6))): every dot
      sounds while there are few, then the rain keeps thickening with the logarithm of the births; no cap per second;
      a random offset for each note inside its frame's 1/30 s (never before the frame); notes of 40 ms, shortened
      where the same pitch strikes again but never under 15 ms (the note is moved to the nearest free pitch of the
      scale in the same octave instead); velocities 40 to 80, the top of the range falling as the density rises.
A file that already exists with the same bytes is left untouched; one that exists with other bytes stops the run
unless --force is given.

Run:  python scripts/music/rain_track.py
"""
import math
import random
import shutil
import struct
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import backing_tracks as bt                                   # noqa: E402  (no build on import)

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

# ------------------------------------------------------------------ constants
DOTS = bt.paths.DOTS
FRAMES_PER_YEAR = 15
T_FRAME0 = bt.T_1899                 # video time of frame 0 of the years (6.000 s)
HOLD_FRAME = 13                      # the frame on which the first dot appears, held
HOLD_EXTRA_FRAMES = 89               # frames n > 13 are at T_FRAME0 + (n + 89) / 30
DATA_END = 1915.0                    # the end of 1914
CAP = 24                             # notes a second, at most
BUCKET = 3.0                         # CAP / FPS tokens a frame, at most this many kept: up to 3 notes in one frame where the
                                     # picture is sparse; on top of it, never more than CAP notes in any second
SEED = 20261207
NOTE_S = 0.060                       # length of a note
VEL = (45, 85)
AXIS_DEG = 34.0                      # the island's long axis: 34 degrees north of east (the direction the video's map,
                                     # turned 34 degrees clockwise, shows as horizontal)
SCALE_PCS = (0, 3, 5, 7, 10)         # C minor pentatonic
P_LO, P_HI = 72, 96                  # C5 … C7
PITCH_PCT = (2, 98)                  # the scale is laid over these percentiles of the EARLY dots' positions along the axis
                                     # (they cluster in the centre: over the whole island nine notes in ten fall on two
                                     # pitches); None = over the whole island's length
CHANNEL = 5                          # MIDI channel 6
PROGRAM = 8                          # General MIDI celesta
TRACK_NAME = "Rain (one note per new dot)"
T_LAST_OFF_LIMIT = 17.2
# the dense variant
DENSE_K, DENSE_B0 = 12, 6            # notes in a year = min(births, round(DENSE_K * log2(1 + births / DENSE_B0)))
DENSE_SEED = 20261208
DENSE_NOTE_S = 0.040
DENSE_MIN_S = 0.015                  # a note is never shortened under this
DENSE_VEL = (40, 80)
DENSE_VEL_DROP = 16                  # the top of the velocity range falls by this much, in proportion to the year's
                                     # notes a second over the densest year's (mean about 60 where sparse, 52 at the densest)
PEG, DOCS = bt.PEG, bt.DOCS
STEM = "vehicles_long_record_rain"
FPS, PPQ = bt.FPS, bt.PPQ
SCALE = [p for p in range(P_LO, P_HI + 1) if p % 12 in SCALE_PCS]


def frame_time(n):
    return T_FRAME0 + (n if n <= HOLD_FRAME else n + HOLD_EXTRA_FRAMES) / FPS


def frame_of(birth):
    """The first frame whose data time, 1899 + (n + 1) / 15, is at or after the birth."""
    return max(0, math.ceil((birth - bt.YEAR_FIRST) * FRAMES_PER_YEAR - 1 - 1e-9))


def year_of(birth):
    """The year whose count the dot belongs to (a count of year y is reached at data time y + 1)."""
    return math.ceil(birth - 1e-9) - 1


def load():
    d = pd.read_parquet(DOTS, columns=["x", "y", "birth"])
    a = math.radians(AXIS_DEG)
    proj_all = d.x.to_numpy(float) * math.cos(a) + d.y.to_numpy(float) * math.sin(a)
    lo, hi = float(proj_all.min()), float(proj_all.max())
    across = d.x.to_numpy(float) * math.cos(-a) + d.y.to_numpy(float) * math.sin(-a)
    assert hi - lo > across.max() - across.min(), "AXIS_DEG is not the island's long axis"
    keep = (d.birth <= DATA_END + 1e-9).to_numpy()
    e = d[keep].copy(); e["proj"] = proj_all[keep]
    e = e.sort_values("birth", kind="stable").reset_index(drop=True)
    e["frame"] = [frame_of(b) for b in e.birth]; e["year"] = [year_of(b) for b in e.birth]
    plo, phi = (lo, hi) if PITCH_PCT is None else (float(np.percentile(e.proj, PITCH_PCT[0])), float(np.percentile(e.proj, PITCH_PCT[1])))
    idx = np.clip(np.floor((e.proj - plo) / (phi - plo) * len(SCALE)).astype(int), 0, len(SCALE) - 1)
    e["pitch"] = [SCALE[i] for i in idx]
    births = e.groupby("year").size().to_dict()
    return e, births, (lo, hi, float(across.max() - across.min()), plo, phi)


def select(e):
    """The capped variant."""
    rng = random.Random(SEED)
    tokens, recent, notes = BUCKET, [], []          # recent: (frame, count) of the last second
    last = int(e.frame.max())
    groups = {n: g for n, g in e.groupby("frame")}
    for n in range(last + 1):
        if n > 0:
            tokens = min(BUCKET, tokens + CAP / FPS)
        g = groups.get(n)
        if g is None:
            continue
        recent = [(f, c) for f, c in recent if f > n - FPS]
        allow = min(int(tokens + 1e-9), CAP - sum(c for _, c in recent))
        k = min(len(g), max(0, allow))
        if k == 0:
            continue
        rows = sorted(rng.sample(list(g.index), k)) if k < len(g) else list(g.index)
        tokens -= k; recent.append((n, k))
        for i, r in enumerate(rows):
            notes.append({"t": frame_time(n) + i / k / FPS, "frame": n, "pitch": int(e.pitch[r]), "year": int(e.year[r]),
                          "vel": rng.randint(*VEL)})
    return notes


def dense_count(b):
    return min(b, round(DENSE_K * math.log2(1 + b / DENSE_B0)))


def select_dense(e, births):
    """The dense variant: a seeded sample of each year's births, each note at a random moment inside its frame."""
    rng = random.Random(DENSE_SEED)
    top = max(dense_count(b) for b in births.values())
    notes = []
    for y, g in e.groupby("year"):
        k = dense_count(len(g))
        rows = sorted(rng.sample(list(g.index), k)) if k < len(g) else list(g.index)
        hi = DENSE_VEL[1] - round(DENSE_VEL_DROP * k / top)
        for r in rows:
            n = int(e.frame[r])
            off = 0.0 if n == HOLD_FRAME else rng.uniform(0.0, 1 / FPS - 0.0015)      # the first dot: on the accent
            notes.append({"t": frame_time(n) + off, "frame": n, "pitch": int(e.pitch[r]), "year": int(y),
                          "vel": rng.randint(DENSE_VEL[0], hi)})
    return sorted(notes, key=lambda n: n["t"])


def build_dense(P, notes):
    """Ticks; no note before its frame; the same pitch struck again shortens the earlier note, but never under
    DENSE_MIN_S: the new note then goes to the nearest free pitch of the scale in its octave (C5–B5, C6–C7)."""
    Y = P.S["years"]; tick_s = Y["us"] / 1e6 / PPQ
    min_t = math.ceil(DENSE_MIN_S / tick_s)
    octave = lambda p: 0 if p < 84 else 1
    last, ev, kept, short, moved, far, dropped, delayed = {}, [], [], 0, 0, 0, 0, 0
    for nt in notes:
        t0 = P.tick(nt["t"])
        if P.sec(t0) < frame_time(nt["frame"]) - 5e-5:       # (the tempo map itself is exact to a few microseconds)
            t0 += 1
        d = P.tick(nt["t"] + DENSE_NOTE_S) - P.tick(nt["t"])

        def free(p):
            a = last.get(p)
            return a is None or a[0] + a[1] <= t0 - 2 or t0 - a[0] - 2 >= min_t
        p0 = nt["pitch"]; i0 = SCALE.index(p0)
        same = sorted((p for p in SCALE if octave(p) == octave(p0)), key=lambda p: (abs(SCALE.index(p) - i0), p))
        other = sorted((p for p in SCALE if octave(p) != octave(p0)), key=lambda p: (abs(SCALE.index(p) - i0), p))
        p = next((q for q in same if free(q)), None)
        if p is None:
            p = next((q for q in other if free(q)), None); far += p is not None
        if p is None:                                        # no pitch free at all: a little later, still inside the frame
            t_end = frame_time(nt["frame"]) + 1 / FPS - 0.001
            while p is None and P.sec(t0 + 1) < t_end:
                t0 += 1
                p = next((q for q in same + other if free(q)), None)
            delayed += p is not None
        if p is None:
            dropped += 1; continue
        moved += p != p0
        a = last.get(p)
        if a is not None and a[0] + a[1] > t0 - 2:
            a[1] = t0 - a[0] - 2; short += 1
        rec = [t0, d, p, nt["vel"]]
        last[p] = rec; ev.append(rec); kept.append(dict(nt, pitch=p, t=P.sec(t0)))
    return sorted(ev), kept, {"short": short, "moved": moved, "far": far, "dropped": dropped, "delayed": delayed, "min_ticks": min_t}


def build(P, notes):
    """Ticks on the backing tracks' tempo map; a note is shortened if the same pitch strikes again before it ends."""
    ev = []
    for nt in notes:
        t0 = P.tick(nt["t"]); ev.append([t0, P.tick(nt["t"] + NOTE_S) - t0, nt["pitch"], nt["vel"]])
    ev.sort(key=lambda x: (x[2], x[0]))
    short = 0
    for a, b in zip(ev, ev[1:]):
        if a[2] == b[2] and a[0] + a[1] > b[0] - 2:
            assert b[0] - a[0] > 6, "two notes of the same pitch at the same moment"
            a[1] = b[0] - a[0] - 2; short += 1
    return sorted(ev), short


def smf(P, ev, program, fixed):
    """Conductor with the tempo map and time signatures of backing_tracks.py (no markers), or one tempo at 120 bpm."""
    if fixed:
        conv = lambda t: round(P.sec(t) * bt.FIXED_BPM / 60 * PPQ)
        cond = [(0, bt.meta(0x03, b"Conductor")), (0, bt.meta(0x51, struct.pack(">I", round(60e6 / bt.FIXED_BPM))[1:])),
                (0, bt.meta(0x58, bytes([4, 2, 24, 8])))]
    else:
        conv = lambda t: t
        cond = [(t, b) for t, b in P.cond if b[:2] != b"\xff\x06"]
    trk = [(0, bt.meta(0x03, TRACK_NAME.encode()))]
    if program:
        trk.append((0, bytes([0xC0 | CHANNEL, PROGRAM])))
    for t, d, p, v in ev:
        a, b = conv(t), conv(t + d)
        trk.append((a, bytes([0x90 | CHANNEL, p, v]))); trk.append((max(b, a + 1), bytes([0x80 | CHANNEL, p, 0])))
    return b"MThd" + struct.pack(">IHHH", 6, 1, 2, PPQ) + bt.track(cond) + bt.track(trk)


def verify(path, notes, births, ref_tempos, program, fixed, say, cap=CAP, vel=VEL, min_len=0.0):
    F = bt.parse(path); T = bt.notes_of(F)          # notes_of asserts pairing and no same-pitch overlap
    assert F["ppq"] == PPQ and len(T) == 2 and T[1]["name"] == TRACK_NAME
    ev = [e for tr in F["tracks"] for e in tr]
    assert not any(e[1] in ("cc", "other") for e in ev), "a controller or other channel event"
    pcs = [e for e in ev if e[1] == "pc"]
    assert (len(pcs) == 1 and pcs[0][0] == 0 and pcs[0][2] == PROGRAM and pcs[0][4] == CHANNEL) if program else not pcs
    assert not any(e[1] == "meta" and e[2] in (0x54, 0x06) for e in ev)
    if fixed:
        assert F["tempos"] == [(0, round(60e6 / bt.FIXED_BPM))]
    else:
        assert F["tempos"] == ref_tempos, "the tempo map differs from backing_tracks.py"
    got = T[1]["notes"]                              # (on s, off s, pitch, velocity), sorted by onset
    assert T[1]["chans"] == {CHANNEL} and len(got) == len(notes)
    want = sorted(notes, key=lambda n: (n["t"], n["pitch"]))
    got = sorted(got, key=lambda n: (round(n[0], 3), n[2]))
    first = min(n[0] for n in got)
    assert abs(first - bt.fr(bt.T_FIRST_AUTO)) <= 0.001
    hold = [n for n in got if first + 0.0011 < n[0] < bt.fr(bt.T_YEARS_RUN) - 0.0011]
    assert not hold, "a note during the hold"
    worst_lo, worst_hi, per_year = 0.0, 0.0, {}
    for w in sorted(notes, key=lambda n: n["t"]):
        per_year[w["year"]] = per_year.get(w["year"], 0) + 1
    by_t = sorted(got, key=lambda n: n[0]); wt = sorted(notes, key=lambda n: n["t"])
    for g, w in zip(by_t, wt):
        dt = g[0] - frame_time(w["frame"])
        assert -0.001 <= dt < 1 / FPS + 0.001, (g, w)
        assert abs(g[0] - w["t"]) <= 0.001
        worst_lo, worst_hi = min(worst_lo, dt), max(worst_hi, dt)
    assert sorted(n[2] for n in got) == sorted(n["pitch"] for n in notes)
    ps = [n[2] for n in got]; vs = [n[3] for n in got]
    assert min(ps) >= P_LO and max(ps) <= P_HI and all(p % 12 in SCALE_PCS for p in ps)
    assert min(vs) >= vel[0] and max(vs) <= vel[1]
    last_off = max(n[1] for n in got)
    assert last_off < T_LAST_OFF_LIMIT
    ons = sorted(n[0] for n in got)
    j, dens = 0, 0
    for i, t in enumerate(ons):                      # the most note-ons in any window of one second
        while ons[j] <= t - 1.0 + 1e-6:
            j += 1
        dens = max(dens, i - j + 1)
    assert cap is None or dens <= cap, dens
    assert sum(per_year.values()) == len(got) and all(per_year.get(y, 0) <= births[y] for y in births)
    lens = [n[1] - n[0] for n in got]
    assert min(lens) >= min_len - 0.0011, min(lens)
    say(f"  {path.name} ({path.stat().st_size} bytes): {len(got)} notes; first note-on {first:.4f} s; none other before {bt.fr(bt.T_YEARS_RUN):.4f} s; "
        f"note minus frame time {1000 * worst_lo:+.2f} to {1000 * worst_hi:+.2f} ms; last note-on {ons[-1]:.3f} s, last note-off {last_off:.3f} s; "
        f"most notes in any second {dens}; pitches {bt.nname(min(ps))} to {bt.nname(max(ps))}, all in the scale; velocities {min(vs)} to {max(vs)}; "
        f"lengths {1000 * min(lens):.0f} to {1000 * max(lens):.0f} ms; {'one program change at tick 0' if program else 'no program change'}; no controller; "
        f"{'one tempo, 120 bpm' if fixed else 'tempo map identical to backing_tracks.py'}: ok")
    return got, last_off, dens


def cue_section(P, notes, births, played, last_off, stamp, dn, dplayed, dlast_off, ddens, dst):
    t0, t1 = notes[0]["t"], max(n["t"] for n in notes)
    bb = lambda s: "{}.{:.2f}".format(*P.barbeat(P.tick(s)))
    L = ["## Rain track\n",
         f"Generated {stamp} by `scripts/music/rain_track.py`; not listened to. One short note (about {1000 * NOTE_S:.0f} ms) each time a dot is added to the picture, "
         f"from the first automobile to the end of 1914; a separate file, `{STEM}.mid`, with one track « {TRACK_NAME} », channel {CHANNEL + 1}, General MIDI program {PROGRAM} (celesta: any small bell, pluck or drop sound will do).\n",
         "| | time (s) | bar.beat |", "|---|---:|---|",
         f"| first note (the first automobile, with the backing track's accent) | {t0:.4f} | {bb(t0)} |",
         f"| second note (the picture leaves the hold) | {sorted(n['t'] for n in notes)[1]:.4f} | {bb(sorted(n['t'] for n in notes)[1])} |",
         f"| last note-on | {t1:.4f} | {bb(t1)} |", f"| last note-off | {last_off:.4f} | {bb(last_off)} |", "",
         f"- Density is capped at {CAP} notes a second (the picture runs at 30 frames a second): where more dots appear, a random subset is played (seed {SEED}). "
         f"In all, {len(notes):,} notes for {sum(births.values()):,} dots; from 1911 the track is at the cap, a steady patter that no longer grows with the picture.",
         "- Pitch: the dot's place along the island's long axis, west low, east high, on the C minor pentatonic scale (C, E flat, F, G, B flat) from C5 to C7; the scale is laid over the stretch where the early dots are (the central part of the island), not over the island's whole length. Velocity 45 to 85 at random.",
         "- It does NOT fade: it stops at the end of 1914 at full density. Fade it out by hand with volume automation, over the last seconds or earlier.",
         f"- In Logic: drag `{STEM}.mid` in at bar 1 and do NOT import its tempo (it carries the same tempo map as the backing tracks, so it lands on the right times in the project that already has that map). "
         f"`{STEM}_plain.mid` is the same without the program change. `{STEM}_fixed.mid` is the time-exact copy for a project at a constant 120 bpm.",
         "- The files hold no controller event and no marker.\n",
         "| year | new dots | notes played |", "|---|---:|---:|"]
    for y in sorted(births):
        L.append(f"| {y} | {births[y]:,} | {played.get(y, 0):,} |")
    L.append(f"| total | {sum(births.values()):,} | {sum(played.values()):,} |")
    L += ["", "### Two variants\n",
          f"The files above (`{STEM}.mid`, `_fixed`, `_plain`) are the CAPPED variant: 24 notes a second is only 12 notes a year, so it reaches its cap in 1905 and stops thickening after about two seconds. "
          f"`{STEM}_dense.mid` (with `_dense_fixed.mid` and `_dense_plain.mid`) is the DENSE variant, not listened to either: notes in a year = min(new dots, round({DENSE_K} × log2(1 + new dots / {DENSE_B0}))), "
          f"so every dot sounds to 1905 and the rain then keeps thickening with the logarithm of the new dots, to {max(dplayed.values()) * 2} notes a second in the densest year; no cap. "
          f"Each note falls at a random moment inside its frame's 1/30 s (the first one exactly on the accent), lasts {1000 * DENSE_NOTE_S:.0f} ms or less (never under {1000 * DENSE_MIN_S:.0f} ms: "
          f"{dst['moved']} notes were moved to a neighbouring pitch of the scale to keep that), with velocities {DENSE_VEL[0]} to {DENSE_VEL[1]}, the top of the range falling to {DENSE_VEL[1] - DENSE_VEL_DROP} in the densest year. "
          f"{len(dn):,} notes; first note-on {dn[0]['t']:.4f} s, last note-on {dn[-1]['t']:.4f} s (bar.beat {bb(dn[-1]['t'])}), last note-off {dlast_off:.4f} s; most notes in any one second {ddens}. "
          "Same track name, channel, program, pitch mapping and tempo map; place it the same way (bar 1, no tempo import), use one variant or the other, and fade by hand.\n",
          "| year | new dots | notes, capped | notes, dense | dense: notes a second |", "|---|---:|---:|---:|---:|"]
    for y in sorted(births):
        L.append(f"| {y} | {births[y]:,} | {played.get(y, 0):,} | {dplayed.get(y, 0):,} | {dplayed.get(y, 0) * round(1 / bt.YEAR_S) if y > bt.YEAR_FIRST else '(one note)'} |")
    L.append(f"| total | {sum(births.values()):,} | {sum(played.values()):,} | {sum(dplayed.values()):,} | |")
    return "\n".join(L) + "\n"


def main():
    stamp = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True).stdout.strip()
    log = []
    say = lambda s: (log.append(s), print(s))
    say(f"rain_track.py, {stamp}")
    before = {f.name: (f.stat().st_size, f.stat().st_mtime_ns) for d in (PEG, DOCS) for f in d.glob("*.mid") if "_rain" not in f.name}
    P = bt.Plan()
    ref_tempos = sorted((t, int.from_bytes(b[3:], "big")) for t, b in P.cond if b[:2] == b"\xff\x51")
    onfile = bt.parse(PEG / f"{bt.STEM}synth_fixed.mid")       # read only: is the synth file on disk where this map puts its accent?
    e, births, (lo, hi, across, plo, phi) = load()
    notes = select(e)
    played = {}
    for n in notes:
        played[n["year"]] = played.get(n["year"], 0) + 1
    say(f"dots: {DOTS.name}; born by data time {DATA_END}: {len(e):,}; long axis {AXIS_DEG:.0f} degrees north of east: {(hi - lo) / 1000:.1f} km (across it {across / 1000:.1f} km)")
    say(f"pitch: the scale's {len(SCALE)} notes laid from {(plo - lo) / 1000:.1f} to {(phi - lo) / 1000:.1f} km from the island's west end (percentiles {PITCH_PCT} of the dots born by {DATA_END}); beyond them the lowest and highest note")
    say(f"frames {int(e.frame.min())} to {int(e.frame.max())}; most births in one frame {int(e.groupby('frame').size().max())}; frames with a birth {e.frame.nunique()}; notes {len(notes):,}")
    say("year   new dots   notes played")
    for y in sorted(births):
        say(f"{y}   {births[y]:8,}   {played.get(y, 0):8,}")
    say(f"total  {sum(births.values()):8,}   {len(notes):8,}")
    cnt = {p: sum(1 for n in notes if n["pitch"] == p) for p in SCALE}
    say("notes by pitch: " + ", ".join(f"{bt.nname(p)} {c}" for p, c in cnt.items()))
    ev, short = build(P, notes)
    say(f"notes shortened because the same pitch strikes again within {1000 * NOTE_S:.0f} ms: {short}")
    PEG.mkdir(parents=True, exist_ok=True); DOCS.mkdir(parents=True, exist_ok=True)
    force = "--force" in sys.argv

    def put(f, data):
        """Write only what is new: a file already there with the same bytes is not touched."""
        for g in (f, DOCS / f.name):
            if g.exists():
                if g.read_bytes() == data:
                    say(f"  {g} exists with the same bytes: left untouched"); continue
                assert force, f"{g} exists with other bytes (use --force to replace it)"
            g.write_bytes(data)

    def three(stem, events, want, **kw):
        out = {}
        for suffix, program, fixed in (("", True, False), ("_fixed", True, True), ("_plain", False, False)):
            f = PEG / f"{stem}{suffix}.mid"
            put(f, smf(P, events, program, fixed))
            out[suffix] = verify(f, want, births, ref_tempos, program, fixed, say, **kw)
            assert (DOCS / f.name).read_bytes() == f.read_bytes()
        a, b = out[""][0], out["_fixed"][0]
        worst = max(max(abs(x[0] - y[0]), abs(x[1] - y[1])) for x, y in zip(sorted(a), sorted(b)))
        assert worst <= 0.002 and [x[2:] for x in sorted(a)] == [y[2:] for y in sorted(b)]
        say(f"  fixed copy against the tempo-mapped file: largest difference in time {1000 * worst:.2f} ms: ok")
        return out
    out = three(STEM, ev, notes)
    # the dense variant
    say("\nDENSE variant: notes in a year = min(births, round(%d x log2(1 + births / %d))); no cap" % (DENSE_K, DENSE_B0))
    dsel = select_dense(e, births)
    dev, dn, dst = build_dense(P, dsel)
    dplayed = {}
    for n in dn:
        dplayed[n["year"]] = dplayed.get(n["year"], 0) + 1
    say("year   new dots   rule   notes   notes a second   mean velocity")
    for y in sorted(births):
        vs = [n["vel"] for n in dn if n["year"] == y]
        say(f"{y}   {births[y]:8,}   {dense_count(births[y]):4d}   {dplayed.get(y, 0):5d}   {dplayed.get(y, 0) / bt.YEAR_S if y > bt.YEAR_FIRST else 0:14.0f}   {sum(vs) / len(vs):13.1f}")
    say(f"total  {sum(births.values()):8,}   {sum(dense_count(b) for b in births.values()):4d}   {len(dn):5d}")
    assert all(dplayed.get(y, 0) + 0 <= dense_count(births[y]) for y in births) and sum(dplayed.values()) + dst["dropped"] == len(dsel)
    say(f"notes shortened by a later note of the same pitch: {dst['short']} (never under {dst['min_ticks']} ticks = {1000 * DENSE_MIN_S:.0f} ms); moved to the nearest free pitch in the same octave: {dst['moved'] - dst['far']}; "
        f"moved to the other octave (none free in its own): {dst['far']}; no pitch free at all: {dst['delayed']} delayed by a few milliseconds inside its frame, {dst['dropped']} dropped")
    say("notes by pitch: " + ", ".join(f"{bt.nname(p)} {sum(1 for n in dn if n['pitch'] == p)}" for p in SCALE))
    dout = three(STEM + "_dense", dev, dn, cap=None, vel=DENSE_VEL, min_len=DENSE_MIN_S)
    say(f"  dense: most notes in any one second {dout[''][2]} (reported, not capped)")
    acc = [n for t in bt.notes_of(onfile) for n in t["notes"] if abs(n[0] - bt.fr(bt.T_FIRST_AUTO)) <= 0.001]
    say(f"  the synth backing file on disk (fixed copy, read only) has {len(acc)} note-on(s) at {bt.fr(bt.T_FIRST_AUTO):.4f} s, the rain's first note")
    # the cue sheet: the section is appended, or replaced if already there
    sec = cue_section(P, sorted(notes, key=lambda n: n["t"]), births, played, out[""][1], stamp,
                      sorted(dn, key=lambda n: n["t"]), dplayed, dout[""][1], dout[""][2], dst)
    for d in (PEG, DOCS):
        c = d / "cue_sheet.md"
        txt = c.read_text() if c.exists() else ""
        i = txt.find("## Rain track")
        c.write_text((txt[:i] if i >= 0 else txt.rstrip("\n") + "\n\n") + sec)
    for d in (PEG, DOCS):
        (d / "rain_checks.txt").write_text("\n".join(log) + "\n")
    after = {f.name: (f.stat().st_size, f.stat().st_mtime_ns) for d in (PEG, DOCS) for f in d.glob("*.mid") if "_rain" not in f.name}
    assert before == after, "an existing .mid changed"
    print(f"no other .mid touched ({len(after)} names checked in the two folders)\nALL CHECKS PASSED")


if __name__ == "__main__":
    main()
