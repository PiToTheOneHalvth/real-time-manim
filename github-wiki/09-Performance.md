> **English** · [简体中文](ZH-09-Performance) · [繁體中文](TW-09-Performance) · [日本語](JA-09-Performance) · [한국어](KO-09-Performance) · [हिन्दी](HI-09-Performance) · [Español](ES-09-Performance) · [Português](PT-09-Performance) · [Français](FR-09-Performance) · [Deutsch](DE-09-Performance) · [Русский](RU-09-Performance)

# 09 Performance by Scene Type

RTM is not uniformly N× faster. A scene made of 9,800 surface faces and a scene made of 10 labels stress different parts of the stack, and the gap against ManimCE and ManimGL depends on which part dominates. This page measures one representative workload per scene type on three machines: the **main table** is the latest full run on the Linux laptop (2026-12-21) with all three engines — RTM, ManimCE and ManimGL — and each engine's default and measured best configuration. It is followed by the earlier XWayland run on the same laptop, a fanless Apple M4 Air and the Windows/Arc reference table (RTM 2.0.12); those historical runs are ManimCE-only and are kept for continuity. Every table states which number is divided by which.

## RTM vs. ManimCE vs. ManimGL

Measured 2026-12-21 on Linux/X11 (16 cores, Intel PTL iGPU), Python 3.14.10, ffmpeg 9.0.2,
`real-time-manim` 2.0.13 (current code, including the automatic GPU batch for dense `Surface` roots),
ManimCE 0.21.0 (Cairo) and ManimGL 1.7.2. The configurations of one workload run back to back in
alternating order, so all engines see the same machine state; 4 s rows are the median of 2 runs,
the 20 s row is 1 run.

| Scene type | Workload | RTM default = best | ManimCE default | ManimCE best | ManimGL default | ManimGL best | Speedup<br>default (CE ÷ RTM · MGL ÷ RTM) | Speedup<br>best (CE ÷ RTM · MGL ÷ RTM) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vector primitives | 120 rotating squares + 2 labels (4 s) | **2.5 s** · 10 ms/f | 6.4 s · 27 ms/f | 6.4 s · 27 ms/f | 4.6 s · 19 ms/f | 4.2 s · 18 ms/f | **CE 2.6×** · MGL 1.8× | **CE 2.6×** · MGL 1.7× |
| Dense vector | 800 rotating circles (4 s) | **3.9 s** · 16 ms/f | 24.5 s · 102 ms/f | 24.5 s · 102 ms/f | 13.0 s · 54 ms/f | 12.9 s · 54 ms/f | **CE 6.3×** · MGL 3.3× | **CE 6.3×** · MGL 3.3× |
| Text | 10 labels with updaters (4 s) | **2.3 s** · 9.6 ms/f | 5.2 s · 22 ms/f | 4.4 s · 18 ms/f | 3.0 s · 12 ms/f | 2.8 s · 12 ms/f | **CE 2.2×** · MGL 1.3× | **CE 1.9×** · MGL 1.2× |
| Static backdrop | 1,200 squares + 8 labels, one rotor (4 s) | **1.7 s** · 7.2 ms/f | 3.7 s · 15 ms/f | 3.7 s · 15 ms/f | 8.7 s · 36 ms/f | 8.3 s · 34 ms/f | **CE 2.1×** · MGL 5.0× | **CE 2.1×** · MGL 4.8× |
| Image | 1600×900 still, slow growth (4 s) | **1.7 s** · 6.9 ms/f | 30.8 s · 128 ms/f | 30.8 s · 128 ms/f | 2.2 s · 9.3 ms/f | 1.9 s · 8.1 ms/f | **CE 18.6×** · MGL 1.4× | **CE 18.6×** · MGL 1.2× |
| Image + scrim | image + 480×270 alpha scrim (4 s) | **1.7 s** · 7.0 ms/f | 55.0 s · 229 ms/f | 55.0 s · 229 ms/f | 2.4 s · 9.9 ms/f | 2.0 s · 8.4 ms/f | **CE 32.8×** · MGL 1.4× | **CE 32.8×** · MGL 1.2× |
| **Long clip — dense vector** | 800 rotating circles (**20 s, 1,200 frames**) | **17.2 s** · 14 ms/f | 119 s · 99 ms/f | 119 s · 99 ms/f | 56.4 s · 47 ms/f | 55.9 s · 47 ms/f | **CE 6.9×** · MGL 3.3× | **CE 6.9×** · MGL 3.3× |
| Dense surface — default (auto GPU) | 9,800 faces, 60 frames | **0.6 s** · 9.7 ms/f | 133 s · 2.22 s/f | 133 s | 0.7 s · 12 ms/f | 0.7 s | **CE 229.1×** · MGL 1.3× | **CE 229.1×** · MGL 1.3× |
| Dense surface — MeshBatch | same faces via `MeshBatch` | **0.09 s** · 1.5 ms/f | 133 s · 2.22 s/f | 133 s | 0.7 s* · 12 ms/f* | 0.7 s* | **CE ~1,500×** · MGL 8.1×* | **CE ~1,500×** · MGL 8.1×* |

### What the columns are

| Column | Exact settings |
| --- | --- |
| **RTM default = best** | `fast_record_scene(scene, out)`: hidden window, one process, `crf 18`, static-layer bake on. The best tuning candidates (`RTM_JOBS=auto` and `RTM_JOBS=4`) did not beat single-process default on any row in this run, so RTM is shown in one merged column. |
| **ManimCE default** | Cairo renderer, 1920×1080@60, `max_inflight_encoders=1`, `crf 23` (CE hardcodes it). |
| **ManimCE best** | the same render plus `CE_INFLIGHT=8` (`config.max_inflight_encoders`) — CE's only wall-clock knob; it only wins on the text row (5.2 s → 4.4 s), otherwise it is within noise or slower. |
| **ManimGL default** | ManimGL 1.7.2 defaults at 1920×1080@60 (default file writer / ffmpeg settings). |
| **ManimGL best** | the fastest of ManimGL default, `libx264rgb` + `pixel_format=rgb32`, and an `ffmpeg -preset veryfast` wrapper. In this run the `-preset veryfast` candidate is the fastest on every timing row. |

### How to read the two right-hand columns

- Each ratio cell lists two numbers, always **competitor ÷ RTM**: the 7th column compares each engine's
  default with RTM default, the 8th compares each engine's best with RTM's best (which is its default,
  since the tuning probes did not win any row). A number above 1 means RTM is faster; the seconds in
  each engine's own cell are that configuration's wall-clock for the clip.
- **Tuning buys nothing at 4 s for RTM.** `RTM_JOBS=auto` probes the scene first (an extra window
  bring-up) and refuses to split below 480 frames, and `RTM_JOBS=4` was slower on every 4 s row. On
  the 20 s row the default single process still won in this run (17.2 s vs 18.8 s for `auto` and
  19.3 s for `jobs4`); that is why RTM's default and best are merged.
- **ManimCE's tuner only moves text here.** `CE_INFLIGHT=8` overlaps one encode with the next draw;
  on 4 s clips there is little overlap and it measures slower on every row except text.
- **The surface rows have no parallel knob** — they are per-frame render costs, so default = best.
  RTM's default dense `Surface` row measures 60 frames of render-only work through `FrameServer`
  (median of 3 runs, 0.58 s = 9.7 ms/frame). CE's figure is a full 60-frame `manim -qh` render
  including startup (133.5 s); ManimGL's is a full 60-frame render including encoding (0.729 s). That
  is conservative for RTM: its figure excludes encoding, while the competitors' include it.
- **ManimGL has no `MeshBatch` equivalent.** For the second surface row the same-geometry ManimGL
  `Surface` timing is used as a stand-in and marked `*` in both the score and the ratio columns.
  The explicit `MeshBatch` API is faster than the automatic default because it skips outlines and
  lighting; the first surface row is the default `Surface` scene with both kept.

## Reading the table

- **Images are the biggest win against ManimCE: 18.6×, and 32.8× with the scrim** (30.8 s → 1.7 s and 55.0 s → 1.7 s). A texture uploads once and the GPU scales it; ManimCE's Cairo path redraws and rescales the image on the CPU every frame while it grows. The alpha scrim is free after its first upload, so adding a second full-screen layer costs almost nothing. Against ManimGL the same rows are much closer: RTM is 1.4× faster at default and 1.2× faster at best on the image rows.
- **Dense 3D now depends on the default route.** A dense opaque `Surface` (≥ 512 faces) is automatically submitted through the native GPU depth mesh — fills, Manim's per-corner lighting and the subpixel outlines in one batch, with no explicit API change. On the 9,800-face rotating `Surface` that takes the old face-by-face painter from **84.0 s / 1,400 ms/f** to **0.58 s / 9.7 ms/f** (60 frames, median of 3), so RTM default is **1.25× faster than ManimGL's 0.729 s** and **229× faster than ManimCE's 133.5 s**. The explicit `MeshBatch` route goes further by dropping outlines and lighting: 1.5 ms/f, ~**1,500×** CE and 8.1× ManimGL's Surface fallback. The Windows 2.0.12 reference measured the old painter at 1.4× — that table predates the automatic GPU path.
- **Vector work scales with the GPU; text and static scenes are encode-bound.** RTM leads both competitors on vector (2.6× CE, 1.8× ManimGL default) and dense vector (6.3× CE, 3.3× ManimGL), and on text/static against CE (2.2×/2.1×); against ManimGL text is close (1.3× default, 1.2× best) while MGL's static row is slower (5.0×). Those ratios are workload- and machine-specific — on the M4 Air below, text and static are **0.77×** and **0.58×** CE because a fast CPU can beat the GPU recorder when there is little to draw. Linux removes that floor by overlapping encoding with the next frame, but the sign still depends on the machine.
- **A single number for "RTM is faster" is misleading.** The README's 1.9–2.8× is a range for mixed 15-second scenes. Per-row numbers are machine-specific (the M4 mix below still averages ~2×, but its light rows invert), so quote the row, the configuration and the machine, not one multiplier.

## The earlier Linux/XWayland run (2026-12-08, same laptop)

This ManimCE-only run is why the main table has no encoder caveat. With the encoder still
synchronous, a 4 s clip spent 7–9 ms of every frame waiting on `ffmpeg.stdin.write`, and the light
rows measured 1.09× (text) and 1.33× (static) instead of the ~1.8–2.0× later. Overlapping the encoder
with the next frame (`perf/linux-pipe-overlap`, #105) removed that floor; the same run also set the
painter baseline (1,586 ms/frame before the vectorised shading pass, against 2,277 ms/frame for CE at
`-qh` — 136–137 s for its 60 frames). Its raw numbers (vector 18, dense 76, text 15, static 9, image 8,
scrim 8 ms/frame; painter 1,586 ms/frame; mesh 1.4 ms/frame) are the same order as the old painter
measurements.

One dependency note from that run: ManimCE 0.21's image path calls
`PIL.Image.fromarray(..., mode=...)`, which Pillow 13 removed, so the CE image rows fail on Pillow 13
regardless of OS. The harness pins Pillow 11.3.0 for CE. RTM is unaffected — it uses Pillow only for
keyframes and the preview bar.

## A second machine: macOS M4 (default settings, historical ManimCE-only run)

The same harness (`scripts/bench/`), the same workloads, measured 2026-12-03 on a MacBook Air M4
(10-core CPU, 10-core GPU, 16 GB, fanless, battery), macOS 27.3, MoltenVK 1.4.2, Python 3.12.
These figures predate the automatic GPU dense-Surface path, so its "Surface — painter" row is the old
face-by-face route, not today's default:

| Row | RTM default | ManimCE 0.21 default | CE default ÷ RTM default |
| --- | ---: | ---: | ---: |
| Vector | 12 ms/f | 16 ms/f | **1.33×** |
| Dense vector | 47 ms/f | 69 ms/f | **1.47×** |
| Text | 13 ms/f | 10 ms/f | **0.77×** |
| Static backdrop | 12 ms/f | 7 ms/f | **0.58×** |
| Image | 10 ms/f | 90 ms/f | **9.0×** |
| Image + scrim | 10 ms/f | 165 ms/f | **16.5×** |
| Surface — painter | 1,293 ms/f | 1,885 ms/f | **1.46×** |
| Surface — mesh | 10.2 ms/f | — | — |

What travels and what does not:

- **The order of magnitude travels for GPU-bound rows.** Images stay at 9–16×, the old painter at
  ~1.5×, dense vector at ~1.5×. The dense-Surface default row is not comparable to the M4's old
  painter row because the automatic GPU batch landed later.
- **The sign does not travel for light rows.** Text and static backdrop run at **77 % and 58 % of
  CE's frame rate** on this Mac (13 vs 10 and 12 vs 7 ms/frame). Both are dominated by the fixed
  cost of reading back and encoding a 1080p frame; the M4 encodes H.264 fast enough that Cairo's
  CPU drawing — which needs no readback at all — wins.
- **Absolute numbers travel even less.** RTM was faster on every row than on the reference laptop
  (vector 27 → 12 ms/f), but CE gained more on the light rows (static 20 → 7 ms/f).

## The Windows reference table (RTM 2.0.12, historical ManimCE-only run)

The published baseline, kept for continuity: the same harness on a Windows 11 laptop (Intel Core
Ultra 7 356H, Arc iGPU, Python 3.12.4, 2026-11). Both columns are **defaults**; the ratio is
**ManimCE ÷ RTM**, median of 3 runs. Its surface rows predate today's automatic GPU batch.

| Scene type | Workload (4 s @ 1080p60) | ManimCE 0.21 | RTM 2.0.12 | CE ÷ RTM |
| --- | --- | ---: | ---: | ---: |
| Vector primitives | 120 rotating squares + 2 labels | 10.1 s · 42 ms/f | 6.6 s · 27 ms/f | **1.5×** |
| Dense vector | 800 rotating circles | 44.3 s · 184 ms/f | 32.7 s · 136 ms/f | **1.4×** |
| Text | 10 labels with updaters | 6.9 s · 29 ms/f | 5.6 s · 23 ms/f | **1.2×** |
| Static backdrop | 1,200 squares + 8 labels, one rotor | 4.8 s · 20 ms/f | 3.4 s · 14 ms/f | **1.4×** |
| Image | 1600×900 still, slow growth | 44.9 s · 187 ms/f | 3.3 s · 14 ms/f | **14×** |
| Image + scrim | image + 480×270 alpha scrim | 83.4 s · 347 ms/f | 2.6 s · 11 ms/f | **32×** |
| Dense surface — painter | 9,800 faces, 60 frames | 4.5 s/frame | 3.2 s/frame | **1.4×** |
| Dense surface — mesh | same faces via `MeshBatch` | 4.5 s/frame | 2.5 ms/frame | **~1,800×** |

The first six rows are complete 240-frame records (median of 3 runs). The last two rows are
per-frame render cost over a 60-frame clip: CE at 1080p60, RTM through `FrameServer`.

## Before / after the optimisation

These are the internal wins that produced the numbers above (from the optimisation records, not all re-measured today):

| Optimisation | Workload | Before | After |
| --- | --- | ---: | ---: |
| **Dense `Surface` automatic GPU batch** | 9,800-face rotating `Surface`, 60 frames | 84.0 s · 1,400 ms/f (legacy painter) | **0.58 s · 9.7 ms/f** (median of 3) |
| Static-layer baking | 1,200 static shapes + one rotor | 160 ms/frame of redraw | one quad per frame |
| Image texture cache | 8 invisible 1600×900 images | 82 ms/frame (67 ms image work) | baseline ~15 ms/frame |
| Repeated `Text` build | 50-character label, second build | 36 ms | 18 ms |
| Indexed batch build | 18,432 quads, unchanged view | 13.4 ms | 0.04 ms (cached) |
| Shaded `MeshMobject` | 9,800-face lathe, orbiting | 3.4–4.2 s/frame | 38–41 ms/frame |
| Mesh bake | 9,800 faces | 0.50 s | 0.137 s |
| Vectorised 3D face shading | 9,800-face rotating `Surface` | 1.82 s/frame | 1.59 s/frame |

The surface row is from the 2026-12-21 measurement; the remaining rows are older optimisation records. The first two rows are per-frame costs and scale with clip length. `Text` and the indexed build are one-off construction costs; the shaded `MeshMobject` row is per-frame; the mesh bake happens once.

## Method

- **Machine**: the Linux and Windows runs are the same laptop — Intel Core Ultra 7 356H (16C), Intel Arc iGPU. The main table is that laptop under NixOS with an **X11** session, Python 3.14.10, ffmpeg 9.0.2, `real-time-manim` 2.0.13 (current code with automatic dense-Surface GPU batching), ManimCE 0.21.0 and ManimGL 1.7.2. The Windows reference table is Windows 11 26200, Python 3.12.4, RTM 2.0.12. The M4 numbers are a separate MacBook Air. The earlier Linux numbers are the same laptop running NixOS (niri 26.04 through XWayland), Python 3.14, ffmpeg 9.0.2, RTM `perf/linux-pipe-overlap` (PR #105) and ManimCE 0.21.0.
- **Harness**: `scripts/bench/` in the repository — the scene-type, image and surface cases behind every row, so the table can be re-run on another machine. ManimGL is driven through the same scene spellings and config files (`mgl_config_default/fast/vf.yml` in the local benchmark workspace); its `fast` candidate swaps to `libx264rgb` + `pixel_format=rgb32`, and `vf` adds `ffmpeg -preset veryfast`.
- **Versions**: the main table is `real-time-manim` 2.0.13 (current code); the Windows reference table is 2.0.12. ManimCE 0.21.0 (Cairo) and ManimGL 1.7.2 from the same source tree. The Linux CE side pins Pillow 11.3.0: ManimCE 0.21 calls `Image.fromarray(..., mode=...)`, which Pillow 13 removed, so image rows fail on 13 regardless of OS.
- **Workloads**: 1920×1080 @ 60 fps, 240 frames (4.0 s), single process; ManimCE caching is disabled (`disable_caching`), RTM runs with its normal in-process caches. Each side runs the same shapes, fonts, colours and updaters; only the renderer differs.
- **Recording**: RTM uses `fast_record_scene` (hidden window, per-frame readback → ffmpeg); ManimCE uses `Scene.render` (Cairo → PyAV); ManimGL uses its normal file writer. All encode H.264 (or `libx264rgb` in the MGL `fast` candidate) at the same resolution and frame rate.
- **Runs**: the 4 s rows interleave the candidates of one workload back to back in alternating order and report the median of 2 runs; the 20 s row is one run. Spread on a laptop can reach 2–3× for the lighter scenes when other work is running, so treat a single row as indicative rather than exact.
- **Surface**: RTM's default and `MeshBatch` timings come from `FrameServer.render_frame` over 60 frames (no encode, median of 3 runs). The default dense-`Surface` scene is 0.5826 s (9.71 ms/frame); `MeshBatch` is 0.09 s (1.5 ms/frame). CE's figure is a single full 60-frame `manim -qh` render of `CESurf` (133.5 s, 2.22 s/frame). ManimGL's surface run is 3 full 60-frame renders of the same-geometry `MGLSurf` scene: its default median is 0.729 s (12 ms/frame), which is also its best candidate this run (`libx264rgb` 0.799 s, `veryfast` 0.754 s). RTM is measured without encoding, so this comparison is conservative for RTM. The automatic GPU batch preserves Manim's per-corner 3D shading (fills and outlines, matching the legacy shading formula) and falls back to the exact legacy painter for transparent/gradient faces, mixed shading, non-uniform geometry with other 3D roots, or fewer than 512 faces; the explicit `MeshBatch` path is still available for scenes that can drop outlines/lighting.
- **Historical tables**: the XWayland/M4/Windows sections are older ManimCE-only runs before the automatic dense-Surface path; their painter/mesh rows are kept as historical baselines, not as today's default.

## Caveats

- Results are workload-specific. A scene with different geometry density, transparency or text volume will move along the same axes but not to the same numbers.
- The renderers do not produce byte-identical images (antialiasing, MSAA and text rasterisation differ), so this is a throughput comparison, not a pixel-diff. The automatic dense-Surface batch compares against ManimCE's 9800-face frame at mean absolute channel difference ~2/255 on the sample frame; the old painter and the new batch differ visually because the old face-by-face Bézier fill path was not depth-correct for this scene.
- Laptop clocks and integrated-GPU memory bandwidth vary with thermals; rerun the harness on the target machine before quoting a number.
- `RTM_JOBS` is only in the tuning candidates: in this run it never beat single-process default (`auto` probes the scene for an extra window bring-up and only splits at ≥ 480 frames; on the 20 s row it measured 18.8 s vs 17.2 s default). That is why the RTM column is merged and why the long row exists.
- ManimGL's `*` mesh-row values are a same-geometry `Surface` fallback, not a ManimGL `MeshBatch`; ManimGL has no equivalent API.

> The caching layers behind these numbers are described in [08 Caching, Performance & Limits](08-Caching-and-Limits).
