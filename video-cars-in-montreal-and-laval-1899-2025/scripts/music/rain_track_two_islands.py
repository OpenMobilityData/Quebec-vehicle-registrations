"""The « rain » tracks for the video « Cars in Montréal and Laval, 1899–2025 » (a note for each new dot, 1899–1914):
from the dots file of the two islands (pools M, R and L), with the rules of the companion folder's
scripts/music/rain_track.py and rain_track_v12.py (which births get a note, the note's time, length and velocity,
the tempo map, the channel), imported and not modified, and two differences:
  - the scale is D minor pentatonic (D F G A C) from D5 to D7 (MIDI 74 to 98; the island's files are C minor
    pentatonic, C5 to C7);
  - the seven position tracks are seven equal bands across the extent of the land of BOTH islands along the
    turned map's horizontal (which is the island of Montréal's own extent: Laval lies within it).
For each variant (capped; dense): <stem>_7tracks.mid (conductor + seven note tracks; track names, tempo, time
signature and note on/off only) and <stem>_plain.mid (one track, no program change).
Drafts: nobody had listened to these files when they were written.

Run:  python scripts/music/rain_track_two_islands.py
Needs the island's dots file and land layer (VLR_CACHE) and this video's (VLR_CACHE2). Writes in <VLR_OUT>/music/
of this folder; if the companion folder's own rain file is found in its output folder, the tempo map is also
compared with that file's.
"""
import math
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import importlib.util                                         # noqa: E402
# this folder's paths.py is loaded under another name: the island's modules import their own module « paths »
_spec = importlib.util.spec_from_file_location("two_islands_paths", Path(__file__).resolve().parents[1] / "paths.py")
P2 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P2)
ISLAND_MUSIC = P2.ISLAND_SCRIPTS / "music"
sys.path.insert(0, str(P2.ISLAND_SCRIPTS)); sys.path.insert(0, str(ISLAND_MUSIC))
import rain_track as rt                                       # noqa: E402  the island's module; main() not run
import rain_track_v12 as rv                                   # noqa: E402  its select/build/smf7 are used as they are

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
import geopandas as gpd                                       # noqa: E402
import shapely                                                # noqa: E402

bt = rt.bt
DOTS = P2.need(P2.DOTS, "the dots file, written by place_dots_two_islands.py")
LANDS = [P2.need(P2.LAND, "the island's land layer"), P2.need(P2.LAND_LAVAL, "Laval's land layer")]
PEG2 = P2.OUT / "music"                  # the output folder of this video's files
DOCS2 = PEG2                             # (a second copy was once kept elsewhere; here both are the same folder)
STEM = "two_islands_rain"
SCALE_PCS = (2, 5, 7, 9, 0)          # D minor pentatonic: D F G A C
P_LO, P_HI = 74, 98                  # D5 ... D7
SCALE = [p for p in range(P_LO, P_HI + 1) if p % 12 in SCALE_PCS]
assert SCALE == [74, 77, 79, 81, 84, 86, 89, 91, 93, 96, 98] and len(SCALE) == len(rt.SCALE), SCALE
SPLIT = 86                           # D6: the two octaves of the scale (the island's code splits its C scale at C6 = 84)
# the island's modules read these names at call time
rt.DOTS = DOTS
rt.SCALE, rt.SCALE_PCS, rt.P_LO, rt.P_HI = SCALE, SCALE_PCS, P_LO, P_HI
FPS, CHANNEL, BANDS = rt.FPS, rt.CHANNEL, rv.BANDS


def build_dense(Pl, notes):
    """rain_track_v12.build_dense with the octave split at D6 instead of C6; nothing else changed."""
    PPQ = rt.PPQ
    Y = Pl.S["years"]; tick_s = Y["us"] / 1e6 / PPQ
    min_t = math.ceil(rt.DENSE_MIN_S / tick_s)
    octave = lambda p: 0 if p < SPLIT else 1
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
    return sorted(ev), kept, {"short": short, "moved": moved, "far": far, "dropped": dropped, "delayed": delayed}


def main():
    stamp = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True).stdout.strip()
    log = []
    say = lambda s: (log.append(s), print(s))
    say(f"rain_track_two_islands.py, {stamp}; dots {DOTS}")
    island_mid = {f: (f.stat().st_size, f.stat().st_mtime_ns) for d in (rt.PEG, rt.DOCS) for f in d.glob("**/*.mid") if not f.name.startswith(STEM)}
    P = bt.Plan()
    ref_tempos = sorted((t, int.from_bytes(b[3:], "big")) for t, b in P.cond if b[:2] == b"\xff\x51")
    isl_file = rt.PEG / "vehicles_long_record_rain_plain.mid"                       # the island's rain file, read only
    if isl_file.exists():
        assert bt.parse(isl_file)["tempos"] == ref_tempos, "the tempo map differs from the island's rain file"
    say(f"tempo map: {len(ref_tempos)} tempo events, the last at tick {ref_tempos[-1][0]}; "
        + ("identical to the island's rain file's" if isl_file.exists() else
           "the island's module's own (its rain file was not found in its output folder: not compared with the file)"))
    e, births, (lo, hi, across, plo, phi) = rt.load()
    assert set(e.pitch) <= set(SCALE)
    pools = pd.read_parquet(DOTS, columns=["pool", "birth"])
    pb = pools[pools.birth <= rt.DATA_END + 1e-9].pool.astype(str).value_counts().to_dict()
    xy = np.vstack([shapely.get_coordinates(gpd.read_parquet(f).geometry.values) for f in LANDS])
    a = math.radians(rt.AXIS_DEG)
    lp = xy[:, 0] * math.cos(a) + xy[:, 1] * math.sin(a)
    l0, l1 = float(lp.min()), float(lp.max())
    e["band"] = np.clip(np.floor((e.proj - l0) / (l1 - l0) * 7).astype(int), 0, 6)
    say(f"scale: D minor pentatonic, MIDI {SCALE}; laid from {(plo - lo) / 1000:.1f} to {(phi - lo) / 1000:.1f} km along the axis "
        f"(percentiles {rt.PITCH_PCT} of the dots born by {rt.DATA_END}), as the island's rule")
    say(f"bands: seven of {(l1 - l0) / 7000:.2f} km across the land of the two islands on the turned map ({(l1 - l0) / 1000:.2f} km); "
        f"rows born by {rt.DATA_END}: {len(e):,} (by pool {pb}); by band: "
        + ", ".join(f"{BANDS[k]} {int((e.band == k).sum()):,}" for k in range(7)))
    PEG2.mkdir(parents=True, exist_ok=True); DOCS2.mkdir(parents=True, exist_ok=True)
    results = {}
    for stem, variant in ((STEM, "capped"), (STEM + "_dense", "dense")):
        say(f"\n{variant.upper()} variant")
        if variant == "capped":
            notes = rv.select(e)
            ev, short = rv.build(P, notes)
            kw = {}
            say(f"notes {len(notes)}; shortened because the same pitch strikes again: {short}")
        else:
            sel = rv.select_dense(e, births)
            ev, notes, dst = build_dense(P, sel)
            kw = dict(cap=None, vel=rt.DENSE_VEL, min_len=rt.DENSE_MIN_S)
            say(f"notes {len(notes)}; shortened {dst['short']}; moved to another pitch {dst['moved']} (other octave {dst['far']}); "
                f"delayed {dst['delayed']}; dropped {dst['dropped']}")
        played = {}
        for n in notes:
            played[n["year"]] = played.get(n["year"], 0) + 1
        say("notes by year: " + ", ".join(f"{y} {played.get(y, 0)}" for y in sorted(births)))
        plain = rt.smf(P, [x[:4] for x in ev], False, False)
        seven = rv.smf7(P, ev)
        for dd in (PEG2, DOCS2):
            (dd / f"{stem}_plain.mid").write_bytes(plain)
            (dd / f"{stem}_7tracks.mid").write_bytes(seven)
        got, last_off, dens = rt.verify(PEG2 / f"{stem}_plain.mid", notes, births, ref_tempos, False, False, say, **kw)
        F = bt.parse(PEG2 / f"{stem}_7tracks.mid"); T = bt.notes_of(F)
        assert F["ppq"] == rt.PPQ and len(T) == 8 and [t["name"] for t in T[1:]] == BANDS and not T[0]["notes"]
        allev = [x for tr in F["tracks"] for x in tr]
        assert all(x[1] in ("meta", "on", "off") for x in allev), "a controller, program or other channel event"
        assert set(x[2] for x in allev if x[1] == "meta") <= {0x03, 0x51, 0x58, 0x2F}
        assert F["tempos"] == ref_tempos and all(t["chans"] <= {CHANNEL} for t in T[1:])
        per = [len(t["notes"]) for t in T[1:]]
        union = sorted((round(n[0], 4), round(n[1], 4), n[2], n[3]) for t in T[1:] for n in t["notes"])
        assert union == sorted((round(n[0], 4), round(n[1], 4), n[2], n[3]) for n in got) and sum(per) == len(notes)
        assert all(n[2] in SCALE for t in T[1:] for n in t["notes"]), "a pitch outside D minor pentatonic, D5 to D7"
        rng_t = [(min(n[0] for n in t["notes"]), max(n[0] for n in t["notes"])) if t["notes"] else (None, None) for t in T[1:]]
        results[variant] = dict(per=per, rng=rng_t, n=len(notes), last_off=last_off, dens=dens, played=played)
        assert (DOCS2 / f"{stem}_7tracks.mid").read_bytes() == seven and (DOCS2 / f"{stem}_plain.mid").read_bytes() == plain
        assert F["tempos"][-1][0] == 92160, F["tempos"][-1][0]
        say(f"  {stem}_7tracks.mid: parses back; conductor + 7 tracks; notes by track " + ", ".join(f"{BANDS[k]} {per[k]}" for k in range(7))
            + f"; sum {sum(per)} = the single track's; every pitch in the scale; last note-off {last_off:.3f} s; most notes in a second {dens}")
    assert island_mid == {f: (f.stat().st_size, f.stat().st_mtime_ns) for d in (rt.PEG, rt.DOCS) for f in d.glob("**/*.mid") if not f.name.startswith(STEM)}, \
        "a file of the island's music folders changed"
    say(f"\nno file of the island's music folders touched ({len(island_mid)} .mid checked)")
    f = lambda v: "—" if v is None else f"{v:.3f}"
    c, dn = results["capped"], results["dense"]
    L = ["## Two-islands video: seven rain tracks by position, D minor pentatonic\n",
         f"Generated {stamp} by `scripts/music/rain_track_two_islands.py` from "
         "`dots_two_islands_final.parquet` (the island of Montréal and Laval); not listened to by anyone. Same rules, note times, "
         f"channel ({CHANNEL + 1}) and tempo map as the island's rain files (last tempo tick 92,160); drag in at bar 1, do NOT import the tempo. "
         "Scale: D minor pentatonic (D F G A C), D5 to D7. The seven tracks are seven bands of equal width across the land: "
         "from the left end to the right end of the land of the two islands. No controller, program or pan event: set each track's pan by hand.\n",
         "| track | suggested pan (−64…+63) | notes, capped | first / last note-on (s) | notes, dense | first / last note-on (s) |",
         "|---|---:|---:|---|---:|---|"]
    for k in range(7):
        L.append(f"| {BANDS[k]} | {rv.PANS[k]:+d} | {c['per'][k]} | {f(c['rng'][k][0])} / {f(c['rng'][k][1])} | {dn['per'][k]} | "
                 f"{f(dn['rng'][k][0])} / {f(dn['rng'][k][1])} |")
    L.append(f"| total | | {c['n']} | | {dn['n']} | |")
    L += ["", "| year | rows born | notes, capped | notes, dense |", "|---|---:|---:|---:|"]
    for y in sorted(births):
        L.append(f"| {y} | {births[y]:,} | {c['played'].get(y, 0)} | {dn['played'].get(y, 0)} |")
    L.append(f"| total | {sum(births.values()):,} | {c['n']} | {dn['n']} |")
    L.append(f"\nLast note-off: capped {c['last_off']:.3f} s, dense {dn['last_off']:.3f} s; most notes in any one second: capped "
             f"{c['dens']}, dense {dn['dens']}. Files: `{STEM}_7tracks.mid`, `{STEM}_plain.mid`, `{STEM}_dense_7tracks.mid`, `{STEM}_dense_plain.mid`.")
    for dd in (PEG2, DOCS2):
        (dd / "cue_sheet_two_islands.md").write_text("\n".join(L) + "\n")
    for dd in (PEG2, DOCS2):
        (dd / "rain_checks_two_islands.txt").write_text("\n".join(log) + "\nALL CHECKS PASSED\n")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
