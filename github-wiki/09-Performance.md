> **English** · [简体中文](ZH-09-Performance) · [繁體中文](TW-09-Performance) · [日本語](JA-09-Performance) · [한국어](KO-09-Performance) · [हिन्दी](HI-09-Performance) · [Español](ES-09-Performance) · [Português](PT-09-Performance) · [Français](FR-09-Performance) · [Deutsch](DE-09-Performance) · [Русский](RU-09-Performance)

# 09 Performance by Scene Type

RTM is not uniformly N× faster. A scene made of 9,800 surface faces and a scene made of 10 labels stress different parts of the stack, and the gap against ManimCE and ManimGL depends on which part dominates. This page measures one representative workload per scene type on three machines: the **main table** is the latest full run on the Linux laptop (2026-12-25) with all three engines — RTM, ManimCE and ManimGL — and each engine's default and measured best configuration. It is followed by the 2026-12-25 Windows remote full run, the earlier XWayland run on the same laptop, a fanless Apple M4 Air and the Windows/Arc reference table (RTM 2.0.12); those historical runs are ManimCE-only and are kept for continuity. Every table states which number is divided by which.

## RTM vs. ManimCE vs. ManimGL

Measured 2026-12-25 on Linux/X11 (`DISPLAY=:1`, 16 cores, Intel PTL iGPU with hardware OpenGL), Python 3.14.10, ffmpeg 9.0.2,
`real-time-manim` 2.0.14 (PR #239 code: native indexed `Surface` fills + `LINE_LIST` wires, native `AddQuadMesh`, 4x MSAA,
cached translation-only glyph-triangle text fills via `AddPaintTriangles`), ManimCE 0.21.0 (Cairo) and ManimGL 1.7.2. Configurations of one workload run back to back in alternating order,
so all engines see the same machine state; 4 s rows are the median of 2 runs, the 20 s row is 1 run, and surface rows
are the median of 3 full 60-frame clip recordings (construct + render + encode + write, module import excluded) for every engine.

| Scene type | Workload | RTM default (best) | ManimCE default | ManimCE best | ManimGL default | ManimGL best | Speedup<br>default (CE ÷ RTM · MGL ÷ RTM) | Speedup<br>best (CE ÷ RTM · MGL ÷ RTM) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vector primitives | 120 rotating squares + 2 labels (4 s) | **2.28 s** · 9.5 ms/f (best 2.28) | 6.84 s · 28.5 ms/f | 6.79 s · 28.3 ms/f | 4.74 s · 19.7 ms/f | 4.21 s · 17.6 ms/f | **CE 3.0×** · MGL 2.1× | **CE 3.0×** · MGL 1.9× |
| Dense vector | 800 rotating circles (4 s) | **3.51 s** · 14.6 ms/f (best 3.51) | 24.78 s · 103.2 ms/f | 24.55 s · 102.3 ms/f | 13.20 s · 55.0 ms/f | 13.16 s · 54.8 ms/f | **CE 7.1×** · MGL 3.8× | **CE 7.0×** · MGL 3.8× |
| Text | 10 labels with updaters (4 s) | **1.78 s** · 7.4 ms/f (best 1.78) | 5.02 s · 20.9 ms/f | 5.02 s · 20.9 ms/f | 3.06 s · 12.8 ms/f | 2.83 s · 11.8 ms/f | **CE 2.8×** · MGL 1.7× | **CE 2.8×** · MGL 1.6× |
| Static backdrop | 1,200 squares + 8 labels, one rotor (4 s) | **1.73 s** · 7.2 ms/f (best 1.73) | 3.79 s · 15.8 ms/f | 3.79 s · 15.8 ms/f | 8.89 s · 37.0 ms/f | 8.54 s · 35.6 ms/f | **CE 2.2×** · MGL 5.1× | **CE 2.2×** · MGL 4.9× |
| Image | 1600×900 still, slow growth (4 s) | **1.58 s** · 6.6 ms/f (best 1.58) | 32.26 s · 134.4 ms/f | 32.05 s · 133.5 ms/f | 2.19 s · 9.1 ms/f | 2.05 s · 8.5 ms/f | **CE 20.5×** · MGL 1.4× | **CE 20.4×** · MGL 1.3× |
| Image + scrim | image + 480×270 alpha scrim (4 s) | **1.55 s** · 6.4 ms/f (best 1.55) | 57.76 s · 240.7 ms/f | 57.67 s · 240.3 ms/f | 2.28 s · 9.5 ms/f | 1.97 s · 8.2 ms/f | **CE 37.4×** · MGL 1.5× | **CE 37.3×** · MGL 1.3× |
| **Long clip — dense vector** | 800 rotating circles (**20 s, 1,200 frames**) | **16.25 s** · 13.5 ms/f (best **12.90 s** jobs4) | 122.48 s · 102.1 ms/f | 120.93 s · 100.8 ms/f | 56.85 s · 47.4 ms/f | 56.85 s · 47.4 ms/f | **CE 7.5×** · MGL 3.5× | **CE 9.4×** · MGL 4.4× |
| Dense surface — default (auto GPU) | 9,800 faces, 60 frames | **0.64 s** · 10.7 ms/f (best **0.46 s** vf23) | 134.09 s · 2.23 s/f | 134.09 s | 0.832 s · 13.9 ms/f | 0.721 s · 12.0 ms/f | **CE 209.5×** · MGL 1.3× | **CE 291.5×** · MGL 1.6× |
| Dense surface — MeshBatch | same faces via `MeshBatch` | **0.67 s** · 11.2 ms/f (best **0.44 s** vf23) | 134.09 s · 2.23 s/f | 134.09 s | 0.832 s* · 13.9 ms/f* | 0.721 s* · 12.0 ms/f* | **CE 200.1×** · MGL 1.2×* | **CE 304.8×** · MGL 1.6×* |

### What the columns are

| Column | Exact settings |
| --- | --- |
| **RTM default (best)** | `fast_record_scene(scene, out)`: hidden window, one process, `crf 18`, static-layer bake on. Best adds `RTM_JOBS=auto/4` (only `RTM_JOBS=4` won the 20 s row, 12.90 s vs 16.25 s default; 4 s rows stayed single-process) and, on the surface rows, `RTM_VIDEO_PRESET=veryfast RTM_VIDEO_CRF=23` (0.46 s default Surface, 0.44 s MeshBatch). |
| **ManimCE default** | Cairo renderer, 1920×1080@60, `max_inflight_encoders=1`, `crf 23` (CE hardcodes it). |
| **ManimCE best** | the same render plus `CE_INFLIGHT=8` (`config.max_inflight_encoders`) — CE's only wall-clock knob; in this run it did not beat CE default on any row. |
| **ManimGL default** | ManimGL 1.7.2 defaults at 1920×1080@60 (default file writer / ffmpeg settings). |
| **ManimGL best** | the fastest of ManimGL default, `libx264rgb` + `pixel_format=rgb32`, and an `ffmpeg -preset veryfast` wrapper. In this run `-preset veryfast` is the fastest on every timing row. |

### How to read the two right-hand columns

- Each ratio cell lists two numbers, always **competitor ÷ RTM**: the 7th column compares each engine's
  default with RTM default, the 8th compares each engine's best with RTM's best. A number above 1 means RTM is faster; the seconds in each engine's own cell are that configuration's wall-clock for the clip.
- **Tuning buys almost nothing at 4 s for RTM.** `RTM_JOBS=auto` probes the scene first (an extra window bring-up) and refuses to split below 480 frames; `RTM_JOBS=4` was slower on every 4 s row. On the 20 s row `RTM_JOBS=4` wins (12.90 s vs 16.25 s default), so RTM best uses it there.
- **ManimCE's tuner did not win this run.** `CE_INFLIGHT=8` was within noise or slower on every row; CE default equals CE best here.
- **The surface rows are full clip wall times for every engine** — construct + render + encode + write, module import excluded, median of 3 runs, same harness for all engines. RTM default Surface is 0.64 s (median of `[0.64, 0.64, 0.67]`), RTM `veryfast+crf23` is 0.46 s; MeshBatch is 0.67 s (0.44 s at vf23); legacy painter is 75.94 s. ManimGL Surface runs are 3 full 60-frame renders each: default 0.832 s, fast 0.789 s, vf **0.721 s** (the fastest). CE's figure is a separate full 60-frame `manim -qh` render of `CESurf` (134.09 s). RTM's automatic path keeps per-corner lighting and outlines, so the comparable default vs default numbers are 0.64 s vs 0.832 s (MGL) and 134.09 s (CE).
- **ManimGL has no `MeshBatch` equivalent.** For the second surface row the same-geometry ManimGL `Surface` timing is used as a stand-in and marked `*` in both the score and the ratio columns. RTM's indexed fill + line-wire batch keeps the same visible fills/outlines as the automatic path; `veryfast+crf23` matches ManimGL's `veryfast` preset/quality setting.

## Reading the table

- **Images are the biggest win against ManimCE: 20.5×, and 37.4× with the scrim** (32.26 s → 1.58 s and 57.76 s → 1.55 s). A texture uploads once and the GPU scales it; ManimCE's Cairo path redraws and rescales the image on the CPU every frame while it grows. The alpha scrim is free after its first upload, so adding a second full-screen layer costs almost nothing. Against ManimGL the same rows are closer: RTM is 1.4× faster at default and 1.3× at best on the image rows.
- **Dense 3D is now faster than both engines end-to-end.** The automatic GPU batch handles the 9,800-face rotating `Surface` in **0.64 s for the full 60-frame clip** (10.7 ms/frame), versus ManimGL default 0.832 s / best 0.721 s and ManimCE 134.09 s. On the same encoding tier, RTM `veryfast+crf23` takes **0.46 s** (MGL best 0.721 s, 1.6× slower). The explicit `MeshBatch` route drops outlines/lighting through `AddQuadMesh` and takes 0.67 s default / 0.44 s vf23. The old legacy painter is kept only as a fallback reference (75.94 s).
- **Vector work scales with the GPU; text and static scenes are encode-bound.** RTM leads both competitors on vector (3.0× CE, 2.1× ManimGL default) and dense vector (7.1× CE, 3.8× ManimGL), and on text/static against CE (2.8×/2.2×) and ManimGL (1.7×/5.1× default). Those ratios are workload- and machine-specific — on the M4 Air below, text and static are **0.77×** and **0.58×** CE because a fast CPU can beat the GPU recorder when there is little to draw. Linux removes that floor by overlapping encoding with the next frame, but the sign still depends on the machine.
- **A single number for "RTM is faster" is misleading.** The README's 1.9–2.8× is a range for mixed 15-second scenes. Per-row numbers are machine-specific (the M4 mix below still averages ~2×, but its light rows invert), so quote the row, the configuration and the machine, not one multiplier.

## Windows remote full 3-engine run (2026-12-25, RTM 2.0.14 / PR #239)

A second full fair run on the available Windows 11 remote machine (AMD Ryzen 16-core CPU, AMD Radeon integrated GPU + NVIDIA RTX 5080, Python 3.12.2, ffmpeg 9.0.2): 1404.9 s elapsed, **0 errors (`DONE_OK`)**. RTM default device selection uses the discrete Vulkan device (RTX 5080); ManimGL's standalone OpenGL context uses the AMD Radeon iGPU. A separate same-GPU validation with `RTM_VULKAN_DEVICE=integrated` (AMD Radeon, same GPU as ManimGL) measured RTM Surface default ~0.67 s (0.66–0.70), vf23 0.60–0.61 s, MeshBatch 0.50–0.52 s, MeshBatch vf23 0.42–0.43 s vs ManimGL default 0.685–0.708 s / vf 0.671–0.696 s — RTM still wins on the same GPU.

| Row | RTM default | CE default | CE best | MGL default | MGL best |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vector (4 s) | **1.805 s** | 5.285 s | 5.285 s | 3.133 s | 2.954 s |
| Dense vector (4 s) | **3.800 s** | 19.880 s | 20.200 s | 9.645 s | 9.634 s |
| Text (4 s) | **2.020 s** | 3.990 s | 3.960 s | 2.447 s | 2.367 s |
| Static (4 s) | **1.500 s** | 2.825 s | 2.930 s | 5.469 s | 5.487 s |
| Image (4 s) | **1.020 s** | 27.735 s | 27.760 s | 1.815 s | 1.641 s |
| Image + scrim (4 s) | **1.005 s** | 51.900 s | 51.825 s | 1.894 s | 1.769 s |
| Heavy (20 s) | **16.640 s** (best 11.360) | 97.430 s | 97.620 s | 43.237 s | 43.191 s |
| Surface default (60 f) | **0.580 s** (vf23 0.500) | 118.530 s | — | 0.707 s | 0.677 s |
| MeshBatch (60 f) | **0.500 s** (vf23 0.410) | 118.530 s | — | 0.707 s* | 0.677 s* |

Windows `RTM_JOBS=auto/4` runs now use the offscreen headless path for FrameServer probes as well as workers; MSAA default is 4x on Windows (matching Linux/macOS) with `RTM_MSAA` override. Raw logs/results are kept in the Desktop `RTM-Bench-Results/final-20261225-windows` directory.

## Windows same-GPU full 3-engine run (2026-12-26, AMD Radeon integrated)

A second full fair run on the same Windows 11 remote machine forces RTM's Vulkan device to the AMD Radeon integrated GPU
(`RTM_VULKAN_DEVICE=integrated`), the same GPU ManimGL's standalone OpenGL context uses: **1429.5 s elapsed, 0 errors
(`DONE_OK`)**. This is the strict same-GPU comparison and includes the cached translation-only glyph-triangle text fast
path (`AddPaintTriangles` + `CheckPaintTriangleBatch`, with the existing bezier run as automatic fallback). Raw logs and
results are in the Desktop `RTM-Bench-Results/final-20261226-windows-samegpu` directory.

| Row | RTM default | RTM best | CE default | CE best | MGL default | MGL best |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vector (4 s) | **2.775 s** | 2.775 s | 5.205 s | 5.205 s | 3.101 s | 2.910 s |
| Dense vector (4 s) | **4.790 s** | **4.200 s** | 19.915 s | 19.915 s | 9.514 s | 9.466 s |
| Text (4 s) | **2.240 s** | 2.240 s | 3.980 s | 3.980 s | 2.385 s | 2.319 s |
| Static (4 s) | **2.130 s** | 2.130 s | 2.805 s | 2.805 s | 5.434 s | 5.374 s |
| Image (4 s) | **1.575 s** | **1.565 s** | 27.740 s | 27.740 s | 1.801 s | 1.589 s |
| Image + scrim (4 s) | **1.705 s** | **1.675 s** | 52.140 s | 51.800 s | 1.833 s | 1.674 s |
| Heavy (20 s) | **22.080 s** | **12.240 s** | 98.010 s | 98.010 s | 41.728 s | 41.728 s |
| Surface default (60 f) | **0.680 s** (vf23 0.600) | **0.600 s** | 118.630 s | — | 0.692 s | 0.675 s |
| MeshBatch (60 f) | **0.500 s** (vf23 0.440) | **0.440 s** | 118.630 s | — | 0.692 s* | 0.675 s* |

Readings:

- **The strict same-GPU text row is now fastest in both columns.** RTM default 2.240 s beats ManimCE 3.980 s (1.78×),
  ManimGL default 2.385 s (1.06×) and ManimGL best 2.319 s (1.04×); the previous same-GPU run had RTM text at 2.910 s
  (slower than ManimGL's 2.38–2.46 s). The first run of a cached root pays the one-off earcut flattening (~30–40 ms for
  10 labels) and later frames submit one cached triangle batch per root; non-translation animation, style changes,
  per-glyph progress/opacity, or a DLL without the new export falls back to the exact per-glyph bezier path.
- **Vector, dense vector, static, image and 20 s heavy rows are fastest at default and best.** Best-vs-best speedups on
  this run are CE 1.88× / MGL 1.05× (vector), CE 4.74× / MGL 2.25× (dense vector), CE 1.78× / MGL 1.04× (text),
  CE 1.32× / MGL 2.52× (static), CE 17.7× / MGL 1.02× (image), CE 8.0× / MGL 3.4× (heavy 20 s).
- **Image + scrim is a best-vs-best tie within 1 ms** (RTM best 1.675 s vs ManimGL vf 1.674 s; RTM default 1.705 s beats
  ManimGL default 1.833 s by 1.08×; CE is 30.6×/30.9× slower). ManimGL `vf` varied from 1.654 to 1.694 s on this row.
- **Surfaces stay ahead on both axes**: RTM default 0.680 s beats ManimGL default 0.692 s; RTM `veryfast+crf23`
  0.600 s beats ManimGL best `vf` 0.675 s by 1.13×; MeshBatch is 0.500 s / 0.440 s vf23 against CE 118.63 s.
  RTM default is 5 ms behind ManimGL's faster `vf` encoding tier on this run, while winning default-vs-default.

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

The first six rows are complete 240-frame records (median of 3 runs). The 2026-12-25 full 3-engine Windows run supersedes these surface rows with full 60-frame clip wall times for every engine.

## Before / after the optimisation

These are the internal wins that produced the numbers above (from the optimisation records, not all re-measured today):

| Optimisation | Workload | Before | After |
| --- | --- | ---: | ---: |
| **Dense `Surface` automatic GPU batch** | 9,800-face rotating `Surface`, 60 frames | 75.9 s · 1,266 ms/f (legacy painter) | **0.64 s · 10.7 ms/f** full clip (median of 3) |
| **Cached glyph-triangle `Text` fills** | 10 labels with updaters, 4 s, AMD Radeon same-GPU | 2.91 s (slower than MGL 2.38 s) | **2.24 s** (faster than MGL default 2.385 / best 2.319 s) |
| Static-layer baking | 1,200 static shapes + one rotor | 160 ms/frame of redraw | one quad per frame |
| Image texture cache | 8 invisible 1600×900 images | 82 ms/frame (67 ms image work) | baseline ~15 ms/frame |
| Repeated `Text` build | 50-character label, second build | 36 ms | 18 ms |
| Indexed batch build | 18,432 quads, unchanged view | 13.4 ms | 0.04 ms (cached) |
| Shaded `MeshMobject` | 9,800-face lathe, orbiting | 3.4–4.2 s/frame | 38–41 ms/frame |
| Mesh bake | 9,800 faces | 0.50 s | 0.137 s |
| Vectorised 3D face shading | 9,800-face rotating `Surface` | 1.82 s/frame | 1.59 s/frame |

The surface row is from the 2026-12-25 measurement (full 60-frame clip); the remaining rows are older optimisation records. The first two rows are per-frame costs and scale with clip length. `Text` and the indexed build are one-off construction costs; the shaded `MeshMobject` row is per-frame; the mesh bake happens once.

## Method

- **Machine**: the main table is Linux/X11 on the 16-core Intel Core Ultra 7 356H + Arc/PTL iGPU laptop (`DISPLAY=:1`, hardware OpenGL for ManimGL), Python 3.14.10, ffmpeg 9.0.2, `real-time-manim` 2.0.14 (PR #239), ManimCE 0.21.0 and ManimGL 1.7.2. The Windows 2026-12-25 table is a separate remote Windows 11 machine (AMD Ryzen, Radeon iGPU + RTX 5080); the historical Windows 2.0.12 and macOS M4 tables are kept below.
- **Harness**: `scripts/bench/` in the repository — the scene-type, image and surface cases behind every row, so the table can be re-run on another machine. ManimGL is driven through the same scene spellings and config files (`mgl_config_default/fast/vf.yml` in the local benchmark workspace); its `fast` candidate swaps to `libx264rgb` + `pixel_format=rgb32`, and `vf` adds `ffmpeg -preset veryfast`.
- **Versions**: the main table, the 2026-12-25 Windows table and the 2026-12-26 Windows same-GPU table are `real-time-manim` 2.0.14 (PR #239 code); historical Windows reference is 2.0.12. The 2026-12-26 run sets `RTM_VULKAN_DEVICE=integrated` for every RTM child process so Vulkan and ManimGL's OpenGL context share the AMD Radeon iGPU. ManimCE 0.21.0 (Cairo) and ManimGL 1.7.2 from the same source tree. The Linux CE side pins Pillow 11.3.0: ManimCE 0.21 calls `Image.fromarray(..., mode=...)`, which Pillow 13 removed, so image rows fail on 13 regardless of OS.
- **Workloads**: 1920×1080 @ 60 fps, 240 frames (4.0 s), single process; ManimCE caching is disabled (`disable_caching`), RTM runs with its normal in-process caches. Each side runs the same shapes, fonts, colours and updaters; only the renderer differs.
- **Recording**: RTM uses `fast_record_scene` (hidden window, per-frame readback → ffmpeg); ManimCE uses `Scene.render` (Cairo → PyAV); ManimGL uses its normal file writer. All encode H.264 (or `libx264rgb` in the MGL `fast` candidate) at the same resolution and frame rate.
- **Runs**: the 4 s rows interleave the candidates of one workload back to back in alternating order and report the median of 2 runs; the 20 s row is one run. Spread on a laptop can reach 2–3× for the lighter scenes when other work is running, so treat a single row as indicative rather than exact.
- **Surface**: all engines are timed by full 60-frame clip wall time (construct + render + encode + write, module import excluded) with 3 reps, using the same harness. RTM default dense-`Surface` is 0.64 s (median of 3) and 0.46 s with `veryfast+crf23`; `MeshBatch` is 0.67 s default / 0.44 s vf23; legacy painter is 75.94 s. CE's figure is one full 60-frame `manim -qh` render of `CESurf` (134.09 s). ManimGL's Surface run is 3 full 60-frame renders of the same-geometry `MGLSurf` scene: default median 0.832 s, fast 0.789 s, vf best 0.721 s. RTM's automatic GPU batch preserves Manim's per-corner 3D shading and subpixel outlines (indexed fill + LINE_LIST wires in one batch); it falls back to the exact legacy painter for transparent/gradient faces, mixed shading, non-uniform geometry with other 3D roots, or fewer than 512 faces. The explicit `MeshBatch` path remains for scenes that can drop outlines/lighting.
- **Historical tables**: the XWayland/M4/Windows sections are older ManimCE-only runs before the automatic dense-Surface path; their painter/mesh rows are kept as historical baselines, not as today's default.

## Caveats

- Results are workload-specific. A scene with different geometry density, transparency or text volume will move along the same axes but not to the same numbers.
- The renderers do not produce byte-identical images (antialiasing, MSAA and text rasterisation differ), so this is a throughput comparison, not a pixel-diff. The automatic dense-Surface batch compares against ManimCE's 9800-face frame at mean absolute channel difference ~2/255 on the sample frame; the old painter and the new batch differ visually because the old face-by-face Bézier fill path was not depth-correct for this scene.
- Laptop clocks and integrated-GPU memory bandwidth vary with thermals; rerun the harness on the target machine before quoting a number.
- `RTM_JOBS` is only in the tuning candidates: on 4 s rows single-process default wins (`auto` probes the scene for an extra window bring-up and only splits at ≥ 480 frames); on the 20 s row `RTM_JOBS=4` wins (12.90 s vs 16.25 s default). Surface rows use the default/vf23 encoder candidates.
- ManimGL's `*` mesh-row values are a same-geometry `Surface` fallback, not a ManimGL `MeshBatch`; ManimGL has no equivalent API.

> The caching layers behind these numbers are described in [08 Caching, Performance & Limits](08-Caching-and-Limits).
