"""Small helpers of the video: the view window and its inverse rotation, the pool of processes that draws the
frames, and the encoding with ffmpeg.

The video is an illustration; an interpolated value is a model, not a count and never a forecast.
Needs: numpy; ffmpeg and ffprobe on the PATH for `finish`."""
import shutil
import subprocess
import sys
import time
from multiprocessing import get_context

import numpy as np

import render_stills as A

FPS = 30
OPEN_S, CLOSE_S = 6, 4                         # the opening and closing cards, seconds
CRFS = (18, 20, 22, 24)
MAX_MB = 30                                    # the low-resolution file is kept under this size
WORKERS = 4                                    # processes drawing frames
STREET_MAX = 0.5
ASPECT = A.ASPECT


def width_text(w):
    return f"{w/1000:.0f}" if w >= 20_000 else f"{w/1000:.1f}"


def unrot(xy, c):
    th = np.radians(A.ROT_DEG)
    return np.column_stack([xy[:, 0] * np.cos(th) - xy[:, 1] * np.sin(th),
                            xy[:, 0] * np.sin(th) + xy[:, 1] * np.cos(th)]) + c


def need_of(c, alive, cen):
    """The width at which each living dot enters the 3:1 window centred on cen."""
    return 2 * np.maximum(np.abs(c.dxy[alive, 0] - cen[0]), np.abs(c.dxy[alive, 1] - cen[1]) * ASPECT)


def view_of(cen, w):
    return (cen[0] - w / 2, cen[0] + w / 2), (cen[1] - w / ASPECT / 2, cen[1] + w / ASPECT / 2)


def street_alpha(w, w0, w_final):
    return float(np.clip(STREET_MAX * np.log(w0 / w) / np.log(w0 / w_final), 0.0, STREET_MAX))


def render_pool(frame_fn, init_fn, init_args=(), keys=()):
    """Draw the frames of the given keys in parallel; a first batch is timed and the pass stops (None) if it
    would take over 25 minutes. Returns the list of the frames' results and the render time."""
    keys = list(keys)
    ctx = get_context("spawn")
    out = []
    with ctx.Pool(WORKERS, initializer=init_fn, initargs=init_args) as pool:
        t1 = time.time()
        warm = keys[5::max(1, len(keys) // (4 * WORKERS))][:4 * WORKERS]   # start-up: every process loads the data
        for _ in pool.imap_unordered(frame_fn, warm, chunksize=1):
            pass
        t2 = time.time()
        probe = keys[::max(1, len(keys) // 120)][:120]
        out += list(pool.imap_unordered(frame_fn, probe, chunksize=2))
        per = (time.time() - t2) / len(probe)
        est = per * len(keys)
        print(f"timing: start-up and {len(warm)} warm-up frames {t2-t1:.1f} s; then {len(probe)} frames in "
              f"{time.time()-t2:.1f} s with {WORKERS} processes = {per:.3f} s a frame; estimate for {len(keys)} "
              f"frames {est/60:.1f} min")
        if est > 25 * 60:
            print("STOPPED: the pass would take more than 25 minutes")
            return None, None
        done = set(probe)
        rest = [k for k in keys if k not in done]
        out += list(pool.imap_unordered(frame_fn, rest, chunksize=8))
    return out, time.time() - t1


def finish(frames, mp4, copy, t_render, n_total, n_rendered, crfs=None, preset="medium", size=(960, 540),
           max_mb=None, min_free_gb=None):
    """The count of frames, the mp4 (crf raised step by step until the file is under MAX_MB), its verification,
    an optional second copy, the removal of the frames."""
    n_files = len(list(frames.glob("f_*.png")))
    assert n_files == n_total, (n_files, n_total)
    print(f"ASSERT OK: {n_files} frame files = {n_total}; {n_rendered} frames rendered in {t_render:.0f} s "
          f"({t_render/n_rendered:.3f} s a frame, {WORKERS} processes)")
    if "--frames-only" in sys.argv:
        return
    ff = shutil.which("ffmpeg")
    assert ff and shutil.which("ffprobe"), "ffmpeg and ffprobe are needed on the PATH"
    crfs = CRFS if crfs is None else crfs
    max_mb = MAX_MB if max_mb is None else max_mb
    for crf in crfs:
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "f_%05d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(crf), "-preset", preset, "-an",
                        "-movflags", "+faststart", str(mp4)], check=True)
        mb = mp4.stat().st_size / 1e6
        print(f"encoded at crf {crf}, preset {preset}: {mb:.1f} MB" + ("" if mb < max_mb else f" (not under {max_mb} MB)"))
        if mb < max_mb:
            break
    pr = subprocess.run([shutil.which("ffprobe"), "-v", "error", "-select_streams",
                         "v:0", "-count_frames", "-show_entries",
                         "stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames:format=duration,size",
                         "-of", "default=nw=1", str(mp4)], check=True, capture_output=True, text=True).stdout
    print("ffprobe:", " ".join(pr.split()))
    info = dict(line.split("=") for line in pr.split())
    assert info["width"] == str(size[0]) and info["height"] == str(size[1]) and info["pix_fmt"] == "yuv420p"
    assert int(info["nb_read_frames"]) == n_total and abs(float(info["duration"]) - n_total / FPS) < 0.05
    print(f"ASSERT OK: {size[0]} x {size[1]}, yuv420p, {n_total} frames, {float(info['duration']):.2f} s, "
          f"{int(info['size'])/1e6:.1f} MB, crf {crf}" + ("" if int(info['size']) / 1e6 < max_mb else
                                                          f"  NOT under {max_mb} MB"))
    if copy is not None:                       # an optional second copy
        copy.parent.mkdir(parents=True, exist_ok=True)
        free = shutil.disk_usage(copy.parent).free / 1e9
        if min_free_gb is not None and free < min_free_gb:
            print(f"second copy NOT written: {free:.1f} GB free on its disk, under {min_free_gb} GB")
        else:
            shutil.copyfile(mp4, copy)
            print(f"second copy written: {copy}")
    if "--keep-frames" not in sys.argv:
        shutil.rmtree(frames)
        print("frames deleted")
