# Scene-type benchmark harness

The scripts behind the **RTM vs. ManimCE** table in
[09 Performance by Scene Type](https://github.com/Team-Axioviva/real-time-manim/wiki/09-Performance).
They used to live only in the git-ignored `out/` tree, so the numbers could not be
reproduced on another machine; this directory is the tracked copy.

Run on the target machine and compare against the table, but do not expect the same
absolute numbers: the published ones come from a Windows laptop (Intel Core Ultra 7,
Arc iGPU, 2026-11). Ratios travel; timings do not.

## Setup

Two interpreters, one per engine, because RTM and ManimCE must not be imported in the
same process:

```bash
# RTM side
python -m venv .venv-rtm && .venv-rtm/bin/pip install -e .

# ManimCE side (the table used 0.21.0 + Cairo; macOS also needs cairo/pango)
python -m venv .venv-ce && .venv-ce/bin/pip install "manim==0.21.0"
```

`ffmpeg` must be on `PATH`.

## Compare both engines in one run

`compare.py` runs every recorded row **interleaved** (`RTM -> CE`, case by case,
repetition by repetition) and prints one ratio table. Use it instead of running the
two `all` batches back to back: on a laptop that drifts, back-to-back batches give
each engine a different machine state, and the ratio absorbs that error.

```bash
python scripts/bench/compare.py                    # rows 1-6, median of 3
python scripts/bench/compare.py --reps 5           # more repetitions
python scripts/bench/compare.py --cases text,static --reps 3
```

```text
case            RTM  ManimCE     CE/RTM
----------------------------------------
vector           27       42      1.56x
heavy           136      184      1.35x
...
```

A second data point (X11 through XWayland, NixOS, same Intel Core Ultra 7
356H + Arc iGPU, Python 3.14, ffmpeg 9.0.2, `--reps 2`; before/after the
predicate cache plus the encoder-overlap change in `recording.py`, both
measured on this row set):

| case | RTM before | RTM after | ManimCE | CE/RTM after |
| --- | ---: | ---: | ---: | ---: |
| vector | 22 ms/f | 18 ms/f | 28 ms/f | 1.57x |
| heavy | 85 ms/f | 76 ms/f | 106 ms/f | 1.41x |
| text | 22 ms/f | 15 ms/f | 24 ms/f | 1.57x |
| static | 12 ms/f | 9 ms/f | 16 ms/f | 1.72x |

The Linux run is where the pipe write actually blocks (~9 ms/frame at
1080p60 x264 `-preset fast`), so an encoder thread overlaps it with the next
frame; macOS measured ~1.2 ms and keeps the synchronous write.

It prints the medians and writes the raw numbers to `out/bench/compare.json`
(hostname, platform, Python version, per-case medians) — send that file back when
reporting a run on another machine. `--rtm-python` / `--ce-python` point at separate
virtualenvs; one interpreter with both packages is fine because each engine runs in
its own subprocess.

Rows 7-8 (the 9,800-face surfaces) are not included: the CE side is a multi-minute
`manim` render rather than a 240-frame record. Run those with the `surface_*`
scripts below.

## Rows and the script that produces each

| Table row | RTM | ManimCE |
| --- | --- | --- |
| Vector primitives — 120 rotating squares + 2 labels | `scene_types_rtm.py vector` | `scene_types_ce.py vector` |
| Dense vector — 800 rotating circles | `scene_types_rtm.py heavy` | `scene_types_ce.py heavy` |
| Text — 10 labels with updaters | `scene_types_rtm.py text` | `scene_types_ce.py text` |
| Static backdrop — 1,200 squares + 8 labels, one rotor | `scene_types_rtm.py static` | `scene_types_ce.py static` |
| Image — 1600×900 still, slow growth | `images_rtm.py` | `images_ce.py` |
| Image + scrim — alpha scrim over the same still | `images_rtm.py scrim` | `images_ce.py scrim` |
| Dense surface — painter | `surface_rtm.py` | `surface_ce.py` (`CESurf`, via `manim`) |
| Dense surface — mesh | `surface_mesh_rtm.py` | — (RTM only) |

## Commands

```bash
# 1-4: 240 frames each -> out/bench/scene_types/{rtm,ce}/<case>.mp4
.venv-rtm/bin/python scripts/bench/scene_types_rtm.py all
.venv-ce/bin/python  scripts/bench/scene_types_ce.py  all

# 5-6: one still, then the same still in both engines
.venv-rtm/bin/python scripts/bench/make_keyframe.py
.venv-rtm/bin/python scripts/bench/images_rtm.py          # and: images_rtm.py scrim
.venv-ce/bin/python  scripts/bench/images_ce.py           # and: images_ce.py scrim

# 7-8: 60 frames, per-frame cost (no encode)
.venv-rtm/bin/python scripts/bench/surface_rtm.py         # add --record for the mp4
.venv-rtm/bin/python scripts/bench/surface_mesh_rtm.py

# CE side of row 7 (CESurf in surface_ce.py)
.venv-ce/bin/manim -ql --disable_caching scripts/bench/surface_ce.py CESurf
```

Every run prints its own timing; the RTM scene-type scripts print
`[rtm] <case> <seconds> s (<ms>/frame, 240 frames)`, which is the figure to put in the
table. Report the median of three runs, as the published numbers do.

## Best of each: sweeping both engines' tunables

"RTM vs CE" on defaults is not the whole story, because the two engines have
different knobs and only one of them uses more than one core:

| Engine | Tunable | Default | What it buys |
| --- | --- | --- | --- |
| ManimCE | `config.max_inflight_encoders` (`CE_INFLIGHT`) | `1` | overlaps partial-movie encoding with the next play |
| RTM | `jobs` (`RTM_JOBS`) | `None` | frame-parallel **processes** — the only multi-core path |

CE pins its rate factor at 23 (`scene_file_writer` hardcodes `crf=23`), so the
sweep runs RTM at `RTM_CRF=23` too; RTM's own default is 18, i.e. higher quality,
and comparing that against CE's 23 flatters CE.

`best_of.py` runs every combination, repeat-major and engine-interleaved (one CE
configuration, then the RTM ones, per repetition), and keeps the **minimum**
wall time per configuration:

```bash
RTM_CRF=23 python scripts/bench/best_of.py --seconds 4 --repeats 2
RTM_CRF=23 python scripts/bench/best_of.py --seconds 12 --scenes heavy --repeats 1
```

```text
| scene | CE best | RTM best | CE / RTM |
| --- | ---: | ---: | ---: |
| vector | 7.14 s (inflight=4) | 2.50 s (jobs=none) | **2.86x** |
```

`BENCH_SECONDS` changes the clip length for single-scene runs (the `ms/frame`
figure follows it). Two things to keep in mind when reading the sweep:

- **`jobs` only wins on long or CPU-heavy clips.** A 240-frame clip pays N
  process start-ups; on `static` every `jobs` value was slower than a single
  pass, while `heavy` went 7.94 s → 4.74 s and a 12 s `heavy` went 23.1 s → 10.6 s.
- **CE's OpenGL renderer is not a usable "best" path on 0.21** (it needs
  `libGL` and is marked experimental); Cairo plus `max_inflight_encoders` is
  its ceiling.

## Hardware encoder (experimental)

The default is x264 (`-crf 18 -preset fast`), which is what every published number
describes. `RTM_VIDEO_ENCODER` swaps in another ffmpeg encoder and
`RTM_VIDEO_BITRATE` (default `12M`) replaces CRF:

```bash
# macOS: the ffmpeg VideoToolbox encoder is only the *pipe* path here -- the
# recorder itself defaults to the native VT path, so opt out first.
RTM_MAC_VT=0 RTM_VIDEO_ENCODER=h264_videotoolbox \
    python scripts/bench/compare.py --cases text,static

# Windows with an Intel iGPU
RTM_VIDEO_ENCODER=h264_qsv RTM_VIDEO_BITRATE=3M python scripts/bench/compare.py --cases text,static
```

Measured caveat (Windows, Core Ultra 7 + Arc, same light scene): x264 12.8 ms/frame,
`h264_qsv` **18.3 ms/frame** at 12M and 25.4 at 3M.  Hardware encode is not free here
because the frame is already in CPU memory after readback: ffmpeg still converts
BGRA to NV12 and uploads it to the encoder, and that costs more than x264's own
conversion.  The zero-copy version (encode from the GPU image, no readback) is a
different, much larger change.  Always measure on the target machine before
quoting a hardware-encoder number.

## macOS VideoToolbox checks

`mac_vt_verify.py` guards the two VT recorder defects that a single successful
recording cannot show: a frozen hold that AVAssetWriter refuses to finish, and a
no-present capture that is one frame ahead (which only appears as a *different*
file across runs). It records in child processes, so each run starts from a clean
native state:

```bash
.venv-rtm/bin/python scripts/bench/mac_vt_verify.py              # all three checks
.venv-rtm/bin/python scripts/bench/mac_vt_verify.py vt --runs 5  # more no-present reps
.venv-rtm/bin/python scripts/bench/mac_vt_verify.py pipe --keep out/mac_vt
```

- **hold** — `Wait(4.0)` with no updaters: 240/240 frames and no `finish` error.
- **vt** — VT present vs no-present decoded framemd5: every aggregate identical.
- **pipe** — x264 pipe present vs no-present: byte-identical mp4.

Exit code 0 = pass, 1 = fail, 2 = not macOS / ffmpeg missing. It needs the
`native/build_mac.sh` build; the script sets `RTM_MAC_VT` and `RTM_NO_PRESENT`
explicitly per run (VideoToolbox is the macOS default now, so `compare.py` is
already measuring the VT path there).

## Notes

- `scene_types_*.py` record 240 frames (4 s at 60 fps); `surface_*.py` time 60 frames
  through `FrameServer.render_frame` without encoding, matching the "per-frame" rows.
- `make_keyframe.py` regenerates the still itself (1600×900 escape-time field), so the
  harness has no dependency on `examples/burning_ship.py` or its cache. Image content
  does not affect the measurement — a texture uploads once and the GPU scales it.
- The CE scripts use `Cambria`; if macOS lacks it, change `font="Cambria"` to a font you
  have (e.g. `"Times New Roman"`) so both engines measure the same thing.
- Outputs land in `out/bench/` (git-ignored).
