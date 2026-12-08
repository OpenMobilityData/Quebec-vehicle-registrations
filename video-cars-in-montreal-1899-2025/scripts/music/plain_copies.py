"""Plain copies of the backing tracks, for a sampler or synth patch that reacts badly to controller data:
every control-change event (CC 7 volume, CC 74 brightness) and every program change is removed, and the track
« Ping (bell) » of the synth file is written one octave lower (C4 to C6 instead of C5 to C7). Notes, times, tempo
map and markers are otherwise identical. Nobody has heard these files.
The video is an illustration; an interpolated value is a model, not a count and never a forecast.
Run:  python scripts/music/plain_copies.py
  ->  <name>_plain.mid beside each <name>.mid in <VLR_OUT>/music/"""
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths

DIRS = [paths.OUT / "music"]
TRANSPOSE = {"Ping (bell)": -12}


def rvlq(b, i):
    v = 0
    while True:
        c = b[i]; i += 1; v = (v << 7) | (c & 0x7F)
        if c < 0x80:
            return v, i


def wvlq(v):
    out = [v & 0x7F]; v >>= 7
    while v:
        out.append((v & 0x7F) | 0x80); v >>= 7
    return bytes(reversed(out))


def events(b):
    """(absolute tick, raw event bytes with explicit status, kind, track name seen so far)"""
    i = 0; tick = 0; st = None; out = []
    while i < len(b):
        dt, i = rvlq(b, i); tick += dt; c = b[i]
        if c == 0xFF:
            ln, j = rvlq(b, i + 2); out.append((tick, b[i:j + ln], "meta", b[i + 1], b[j:j + ln])); i = j + ln; continue
        if c in (0xF0, 0xF7):
            ln, j = rvlq(b, i + 1); out.append((tick, b[i:j + ln], "sysex", None, None)); i = j + ln; continue
        if c & 0x80:
            st = c; i += 1
        n = 1 if (st & 0xF0) in (0xC0, 0xD0) else 2
        out.append((tick, bytes([st]) + b[i:i + n], "chan", st & 0xF0, None)); i += n
    return out


def convert(src):
    d = src.read_bytes()
    assert d[:4] == b"MThd"
    fmt, ntr, ppq = struct.unpack(">HHH", d[8:14])
    p = 14; tracks = []; report = []
    for _ in range(ntr):
        assert d[p:p + 4] == b"MTrk"
        n = struct.unpack(">I", d[p + 4:p + 8])[0]; ev = events(d[p + 8:p + 8 + n]); p += 8 + n
        name = next((x[4].decode("utf8", "replace") for x in ev if x[2] == "meta" and x[3] == 3), "")
        shift = TRANSPOSE.get(name, 0)
        keep = []; dropped = 0; notes = 0; lo, hi = 127, 0
        for tick, raw, kind, a, _ in ev:
            if kind == "chan" and a in (0xB0, 0xC0):
                dropped += 1; continue
            if kind == "chan" and a in (0x80, 0x90):
                pitch = raw[1] + shift
                assert 0 <= pitch <= 127
                raw = bytes([raw[0], pitch, raw[2]])
                if a == 0x90 and raw[2] > 0:
                    notes += 1; lo, hi = min(lo, pitch), max(hi, pitch)
            keep.append((tick, raw))
        body = b""; last = 0
        for tick, raw in keep:                    # the order within a tick is the source's
            body += wvlq(tick - last) + raw; last = tick
        tracks.append(b"MTrk" + struct.pack(">I", len(body)) + body)
        report.append(f"    {name or '(no name)'}: {notes} notes" + (f", pitches {lo} to {hi}" if notes else "")
                      + f"; {dropped} controller or program event(s) removed" + (f"; transposed {shift}" if shift else ""))
    out = d[:14] + b"".join(tracks)
    dst = src.with_name(src.stem + "_plain.mid")
    dst.write_bytes(out)
    return dst, report


for style in ("strings", "jazz", "synth"):
    for folder in DIRS:
        src = folder / f"vehicles_long_record_backing_{style}.mid"
        dst, rep = convert(src)
        if folder == DIRS[-1]:
            print(dst.name); print("\n".join(rep))
# check: same note-on count and times as the source, track by track
for style in ("strings", "jazz", "synth"):
    a = DIRS[-1] / f"vehicles_long_record_backing_{style}.mid"; b = a.with_name(a.stem + "_plain.mid")

    def ons(path):
        d = path.read_bytes(); ntr = struct.unpack(">H", d[10:12])[0]; p = 14; res = []
        for _ in range(ntr):
            n = struct.unpack(">I", d[p + 4:p + 8])[0]
            res.append([t for t, raw, k, x, _ in events(d[p + 8:p + 8 + n]) if k == "chan" and x == 0x90 and raw[2] > 0]); p += 8 + n
        return res
    assert ons(a) == ons(b), style
print("note-on times identical to the sources, track by track: ok")
