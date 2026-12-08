"""The « rain » tracks of the opening years: one small note each time a dot is added to the picture, from the first
automobile (6.433 s) to the end of 1914, in two variants (capped at 24 notes a second; dense), each written as
  <name>_7tracks.mid  a type-1 file: the conductor (tempo and time-signature meta only) and SEVEN note tracks, the
                      notes split by the dot's HORIZONTAL position in the whole-island frame as drawn (the turned
                      map's x; seven equal-width bands from the leftmost to the rightmost point of the land layer);
                      no controller, no program change, no pan event: track names and note on/off only;
  <name>_plain.mid    the same notes on one track, without program change.
The rules (which births get a note, its time, pitch, length and velocity, the tempo map, the channel) are those of
rain_track.py, imported; four of its functions are repeated here with one more field, the band. A « birth » is a
row of the dots file born by data time 1915.0: a dot removed and born again in the period is a new row.

The video is an illustration; an interpolated value is a model, not a count and never a forecast. Nobody had listened to these files when they were
written.

Needs: the dots file and the land layer in <VLR_CACHE>; numpy, pandas, geopandas, shapely.
Run:  python scripts/music/rain_track_v12.py
  ->  <VLR_OUT>/music/: the four .mid files, rain_checks.txt, and a section appended to cue_sheet.md if it exists.
"""
import math
import random
import struct
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rain_track as rt                                       # noqa: E402  (its main() is not run)

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
import geopandas as gpd                                       # noqa: E402
import shapely                                                # noqa: E402

bt = rt.bt
paths = bt.paths
rt.DOTS = paths.need(paths.DOTS, "the dots file, written by place_dots_v12.py")
LAND = paths.need(paths.LAND, "the land layer")
PEG, DOCS = rt.PEG, rt.DOCS
OLD = "rain_old_dots"
BANDS = ["Rain 1 far left", "Rain 2 left", "Rain 3 centre-left", "Rain 4 centre", "Rain 5 centre-right",
         "Rain 6 right", "Rain 7 far right"]
PANS = [-63, -42, -21, 0, 21, 42, 63]
CHANNEL = rt.CHANNEL                                          # the existing files' channel (MIDI channel 6)
P, FPS = None, rt.FPS


def select(e):
    """rain_track.select, with the band carried."""
    rng = random.Random(rt.SEED)
    tokens, recent, notes = rt.BUCKET, [], []
    last = int(e.frame.max())
    groups = {n: g for n, g in e.groupby("frame")}
    for n in range(last + 1):
        if n > 0:
            tokens = min(rt.BUCKET, tokens + rt.CAP / FPS)
        g = groups.get(n)
        if g is None:
            continue
        recent = [(f, c) for f, c in recent if f > n - FPS]
        allow = min(int(tokens + 1e-9), rt.CAP - sum(c for _, c in recent))
        k = min(len(g), max(0, allow))
        if k == 0:
            continue
        rows = sorted(rng.sample(list(g.index), k)) if k < len(g) else list(g.index)
        tokens -= k; recent.append((n, k))
        for i, r in enumerate(rows):
            notes.append({"t": rt.frame_time(n) + i / k / FPS, "frame": n, "pitch": int(e.pitch[r]), "year": int(e.year[r]),
                          "vel": rng.randint(*rt.VEL), "band": int(e.band[r])})
    return notes


def select_dense(e, births):
    """rain_track.select_dense, with the band carried."""
    rng = random.Random(rt.DENSE_SEED)
    top = max(rt.dense_count(b) for b in births.values())
    notes = []
    for y, g in e.groupby("year"):
        k = rt.dense_count(len(g))
        rows = sorted(rng.sample(list(g.index), k)) if k < len(g) else list(g.index)
        hi = rt.DENSE_VEL[1] - round(rt.DENSE_VEL_DROP * k / top)
        for r in rows:
            n = int(e.frame[r])
            off = 0.0 if n == rt.HOLD_FRAME else rng.uniform(0.0, 1 / FPS - 0.0015)
            notes.append({"t": rt.frame_time(n) + off, "frame": n, "pitch": int(e.pitch[r]), "year": int(y),
                          "vel": rng.randint(rt.DENSE_VEL[0], hi), "band": int(e.band[r])})
    return sorted(notes, key=lambda n: n["t"])


def build(Pl, notes):
    """rain_track.build, each event carrying its band as a fifth value."""
    ev = []
    for nt in notes:
        t0 = Pl.tick(nt["t"]); ev.append([t0, Pl.tick(nt["t"] + rt.NOTE_S) - t0, nt["pitch"], nt["vel"], nt["band"]])
    ev.sort(key=lambda x: (x[2], x[0]))
    short = 0
    for a, b in zip(ev, ev[1:]):
        if a[2] == b[2] and a[0] + a[1] > b[0] - 2:
            assert b[0] - a[0] > 6, "two notes of the same pitch at the same moment"
            a[1] = b[0] - a[0] - 2; short += 1
    return sorted(ev), short


def build_dense(Pl, notes):
    """rain_track.build_dense, each event carrying its band as a fifth value."""
    SCALE, PPQ = rt.SCALE, rt.PPQ
    Y = Pl.S["years"]; tick_s = Y["us"] / 1e6 / PPQ
    min_t = math.ceil(rt.DENSE_MIN_S / tick_s)
    octave = lambda p: 0 if p < 84 else 1
    last, ev, kept, short, moved, far, dropped, delayed = {}, [], [], 0, 0, 0, 0, 0
    for nt in notes:
        t0 = Pl.tick(nt["t"])
        if Pl.sec(t0) < rt.frame_time(nt["frame"]) - 5e-5:
            t0 += 1
        d = Pl.tick(nt["t"] + rt.DENSE_NOTE_S) - Pl.tick(nt["t"])

        def free(p):
            a = last.get(p)
            return a is None or a[0] + a[1] <= t0 - 2 or t0 - a[0] - 2 >= min_t
        p0 = nt["pitch"]; i0 = SCALE.index(p0)
        same = sorted((p for p in SCALE if octave(p) == octave(p0)), key=lambda p: (abs(SCALE.index(p) - i0), p))
        other = sorted((p for p in SCALE if octave(p) != octave(p0)), key=lambda p: (abs(SCALE.index(p) - i0), p))
        p = next((q for q in same if free(q)), None)
        if p is None:
            p = next((q for q in other if free(q)), None); far += p is not None
        if p is None:
            t_end = rt.frame_time(nt["frame"]) + 1 / FPS - 0.001
            while p is None and Pl.sec(t0 + 1) < t_end:
                t0 += 1
                p = next((q for q in same + other if free(q)), None)
            delayed += p is not None
        if p is None:
            dropped += 1; continue
        moved += p != p0
        a = last.get(p)
        if a is not None and a[0] + a[1] > t0 - 2:
            a[1] = t0 - a[0] - 2; short += 1
        rec = [t0, d, p, nt["vel"], nt["band"]]
        last[p] = rec; ev.append(rec); kept.append(dict(nt, pitch=p, t=Pl.sec(t0)))
    return sorted(ev), kept, {"short": short, "moved": moved, "far": far, "dropped": dropped, "delayed": delayed, "min_ticks": min_t}


def smf7(Pl, ev):
    """Conductor (tempo map and time signatures of backing_tracks.py, no marker) and seven note tracks."""
    cond = [(t, b) for t, b in Pl.cond if b[:2] != b"\xff\x06"]
    out = b"MThd" + struct.pack(">IHHH", 6, 1, 8, rt.PPQ) + bt.track(cond)
    for k, name in enumerate(BANDS):
        trk = [(0, bt.meta(0x03, name.encode()))]
        for t, d, p, v, band in ev:
            if band == k:
                trk.append((t, bytes([0x90 | CHANNEL, p, v]))); trk.append((max(t + d, t + 1), bytes([0x80 | CHANNEL, p, 0])))
        out += bt.track(trk)
    return out


def main():
    global P
    stamp = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True).stdout.strip()
    log = []
    say = lambda s: (log.append(s), print(s))
    say(f"rain_track_v12.py, {stamp}; dots {rt.DOTS.name}")
    PEG.mkdir(parents=True, exist_ok=True)
    before = {f.name: (f.stat().st_size, f.stat().st_mtime_ns) for d in (PEG, DOCS) for f in d.glob("*.mid") if "_rain" not in f.name}
    P = bt.Plan()
    ref_tempos = sorted((t, int.from_bytes(b[3:], "big")) for t, b in P.cond if b[:2] == b"\xff\x51")
    old_tempos = ref_tempos
    if (PEG / OLD / "vehicles_long_record_rain.mid").exists():      # earlier files, if kept: the same tempo map
        old_tempos = bt.parse(PEG / OLD / "vehicles_long_record_rain.mid")["tempos"]
        old_tempos_d = bt.parse(PEG / OLD / "vehicles_long_record_rain_dense.mid")["tempos"]
        assert old_tempos == ref_tempos == old_tempos_d
        say(f"tempo map: {len(ref_tempos)} tempo events, the last at tick {ref_tempos[-1][0]}; identical to the earlier files' "
            f"({OLD}/vehicles_long_record_rain.mid and _dense.mid: last tempo tick {old_tempos[-1][0]})")
    else:
        say(f"tempo map: {len(ref_tempos)} tempo events, the last at tick {ref_tempos[-1][0]} (that of backing_tracks.py)")
    e, births, (lo, hi, across, plo, phi) = rt.load()
    # the band: the turned map's x (the same projection as the pitch's) over the land layer's extent
    land = gpd.read_parquet(LAND)
    xy = shapely.get_coordinates(land.geometry.values)
    a = math.radians(rt.AXIS_DEG)
    lp = xy[:, 0] * math.cos(a) + xy[:, 1] * math.sin(a)
    l0, l1 = float(lp.min()), float(lp.max())
    e["band"] = np.clip(np.floor((e.proj - l0) / (l1 - l0) * 7).astype(int), 0, 6)
    say(f"bands: seven of {(l1 - l0) / 7000:.2f} km each across the land layer's extent on the turned map "
        f"({(l1 - l0) / 1000:.2f} km from its leftmost to its rightmost point); dots born by {rt.DATA_END}: {len(e):,}; "
        f"by band: " + ", ".join(f"{BANDS[k]} {int((e.band == k).sum()):,}" for k in range(7)))
    d = pd.read_parquet(rt.DOTS, columns=["x", "y", "pool", "birth"])
    d = d[d.birth <= rt.DATA_END + 1e-9]
    reb = int(d.duplicated(["x", "y", "pool"]).sum())
    say(f"rows born by {rt.DATA_END} at a position already used by an earlier row (a dot born again): {reb} of {len(d):,}; "
        f"each row is a birth for the rules, as in rain_track.py")
    say(f"pitch: the scale laid from {(plo - lo) / 1000:.1f} to {(phi - lo) / 1000:.1f} km along the axis (percentiles "
        f"{rt.PITCH_PCT} of these dots), as rain_track.py does")
    say("year   new dots (rows born)")
    for y in sorted(births):
        say(f"{y}   {births[y]:8,}")
    results = {}
    for stem, variant in ((rt.STEM, "capped"), (rt.STEM + "_dense", "dense")):
        say(f"\n{variant.upper()} variant")
        if variant == "capped":
            notes = select(e)
            ev, short = build(P, notes)
            kw = {}
            say(f"notes {len(notes)}; shortened because the same pitch strikes again: {short}")
        else:
            sel = select_dense(e, births)
            ev, notes, dst = build_dense(P, sel)
            kw = dict(cap=None, vel=rt.DENSE_VEL, min_len=rt.DENSE_MIN_S)
            say(f"notes {len(notes)}; shortened {dst['short']}; moved to another pitch {dst['moved']} (other octave "
                f"{dst['far']}); delayed {dst['delayed']}; dropped {dst['dropped']}")
        played = {}
        for n in notes:
            played[n["year"]] = played.get(n["year"], 0) + 1
        say("notes by year: " + ", ".join(f"{y} {played.get(y, 0)}" for y in sorted(births)))
        plain = rt.smf(P, [x[:4] for x in ev], False, False)
        seven = smf7(P, ev)
        info = {}
        for dd in (PEG, DOCS):
            (dd / f"{stem}_plain.mid").write_bytes(plain)
            (dd / f"{stem}_7tracks.mid").write_bytes(seven)
        got, last_off, dens = rt.verify(PEG / f"{stem}_plain.mid", notes, births, ref_tempos, False, False, say, **kw)
        # the seven-track file, parsed back
        f7 = PEG / f"{stem}_7tracks.mid"
        F = bt.parse(f7); T = bt.notes_of(F)
        assert F["ppq"] == rt.PPQ and len(T) == 8 and [t["name"] for t in T[1:]] == BANDS
        allev = [x for tr in F["tracks"] for x in tr]
        assert not any(x[1] in ("cc", "pc", "other") for x in allev), "a controller, program or other channel event"
        metas = sorted(set(x[2] for x in allev if x[1] == "meta"))
        assert set(metas) <= {0x03, 0x51, 0x58, 0x2F}, [hex(m) for m in metas]
        assert all(x[1] in ("meta", "on", "off") for x in allev), sorted(set(x[1] for x in allev))
        assert F["tempos"] == ref_tempos and F["tempos"][-1][0] == old_tempos[-1][0]
        assert not T[0]["notes"]
        per = [len(t["notes"]) for t in T[1:]]
        assert sum(per) == len(got) == len(notes), (per, len(got))
        assert all(t["chans"] <= {CHANNEL} for t in T[1:])
        union = sorted((round(n[0], 4), round(n[1], 4), n[2], n[3]) for t in T[1:] for n in t["notes"])
        single = sorted((round(n[0], 4), round(n[1], 4), n[2], n[3]) for n in got)
        assert union == single, "the seven tracks together are not the single track's notes"
        assert (DOCS / f7.name).read_bytes() == f7.read_bytes() and (DOCS / f"{stem}_plain.mid").read_bytes() == plain
        rng_t = [(min(n[0] for n in t["notes"]), max(n[0] for n in t["notes"])) if t["notes"] else (None, None) for t in T[1:]]
        say(f"  {f7.name} ({f7.stat().st_size} bytes): parses back; 8 tracks (conductor + 7); notes by track "
            + ", ".join(f"{BANDS[k]} {per[k]}" for k in range(7)) + f"; sum {sum(per)} = the single track's {len(got)}; "
            f"the same notes (time, length, pitch, velocity) as the single track; events: meta types "
            f"{[hex(m) for m in metas]} (track name, tempo, time signature, end of track) and note on/off only, all on "
            f"channel {CHANNEL + 1}; no controller, no program change, no pan; tempo map identical to backing_tracks.py; last "
            f"tempo tick {F['tempos'][-1][0]} = the earlier files'")
        results[variant] = dict(per=per, rng=rng_t, n=len(got), last_off=last_off, dens=dens, played=played)
    after = {f.name: (f.stat().st_size, f.stat().st_mtime_ns) for d in (PEG, DOCS) for f in d.glob("*.mid") if "_rain" not in f.name}
    assert before == after, "an existing .mid changed"
    say(f"\nno backing .mid touched ({len(after)} names checked in the two folders)")
    # cue sheet
    f = lambda v: "—" if v is None else f"{v:.3f}"
    L = ["## Seven rain tracks by position (final dots of version 12)\n",
         f"Generated {stamp} by `scripts/music/rain_track_v12.py` from `dots_v12_final.parquet`; "
         "not listened to by anyone. The earlier rain files (old dots; the section « Rain track » above describes them) are in "
         f"`{OLD}/`. Same rules, times, pitches, channel ({CHANNEL + 1}) and tempo map as before; drag in at bar 1, do NOT import the tempo.\n",
         f"- `{rt.STEM}_7tracks.mid` (capped) and `{rt.STEM}_dense_7tracks.mid` (dense): seven note tracks split by the new dot's "
         "horizontal place in the whole-island picture, seven bands of equal width from the island's left end to its right end. "
         "No controller, program or pan event in the files: set each track's pan by hand (or put the seven in a summing stack).",
         f"- `{rt.STEM}_plain.mid` and `{rt.STEM}_dense_plain.mid`: the same notes on one track.\n",
         "| track | suggested pan (−64…+63) | notes, capped | first / last note-on (s) | notes, dense | first / last note-on (s) |",
         "|---|---:|---:|---|---:|---|"]
    c, dn = results["capped"], results["dense"]
    for k in range(7):
        L.append(f"| {BANDS[k]} | {PANS[k]:+d} | {c['per'][k]} | {f(c['rng'][k][0])} / {f(c['rng'][k][1])} | {dn['per'][k]} | "
                 f"{f(dn['rng'][k][0])} / {f(dn['rng'][k][1])} |")
    L.append(f"| total | | {c['n']} | | {dn['n']} | |")
    L += ["", "| year | rows born | notes, capped | notes, dense |", "|---|---:|---:|---:|"]
    for y in sorted(births):
        L.append(f"| {y} | {births[y]:,} | {c['played'].get(y, 0)} | {dn['played'].get(y, 0)} |")
    L.append(f"| total | {sum(births.values()):,} | {c['n']} | {dn['n']} |")
    L.append(f"\nThe early dots are near the centre of the island, so most notes fall on the middle tracks. Last note-off: capped "
             f"{c['last_off']:.3f} s, dense {dn['last_off']:.3f} s; most notes in any one second: capped {c['dens']}, dense {dn['dens']}.")
    sec = "\n".join(L) + "\n"
    for dd in (PEG, DOCS):
        cs = dd / "cue_sheet.md"
        txt = cs.read_text() if cs.exists() else ""
        i = txt.find("## Seven rain tracks by position")
        cs.write_text((txt[:i] if i >= 0 else txt.rstrip("\n") + "\n\n") + sec)
        (dd / "rain_checks.txt").write_text("\n".join(log) + "\nALL CHECKS PASSED\n")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
