# RTM agent wiki

> Condensed reference for AI agents, not a human manual: dense, greppable, English only on purpose.
> The human manual is [`../zh_CN/`](../zh_CN/README.md) (the source of truth) with
> [`../en_US/`](../en_US/README.md) as its mirror; the other `RTM-Wiki/<lang>/` trees are translations
> of *that*, not of this folder, and may lag a revision. On any conflict the `real_time_manim/` source
> tree wins. Errors here are fixed by PR, not by an issue.
>
> **No repository clone?** The wheel carries this folder at `real_time_manim/_agent/`:
> `real_time_manim.agent_docs()` returns the path, `real_time_manim.llms()` the index as text, and
> `python -m real_time_manim` prints it (`--full` for every page concatenated, `--path` for the folder).

## 0. Start here

Read in this order; stop as soon as the task is answered.

1. **A new machine, or a traceback before the first frame?** [`setup.md`](setup.md) — the ten-second
   triage, the one-second render that proves GPU + ffmpeg + encoder, and the four prerequisites
   (display, Vulkan driver, `ffmpeg`, fonts).
2. **Making a film a person will watch?** [`runbook.md`](runbook.md), top to bottom. It is the tested
   pipeline: storyboard, scaffold, beat timings, HUD numbers, stills QA, recording and delivery.
   [`filmcraft.md`](filmcraft.md) explains why those numbers are what they are.
3. **Otherwise:** this page for the model and the rules (§1–§8), then the domain page for the
   feature you are about to touch — the map is in §9.
4. **A frame looks wrong?** [`debug.md`](debug.md) — which artifact answers the question, then the
   trace that names the layer.
5. **Adding `jobs=` or "optimising"?** [`perf.md`](perf.md) — the default already wins below 8 s.
6. **An error you do not recognise?** [`gotchas.md`](gotchas.md) is organised by error text.

The five-line scene in §1 is the *smallest runnable scene*, not a film.

## 1. TL;DR — minimal runnable

```python
from real_time_manim import Scene, Square, Create, Wait, BLUE, YELLOW, Text, UP
from real_time_manim.vulkan_bind import MLWindow

class MyScene(Scene):
    def construct(self):
        win = MLWindow(960, 540)      # 1920x1080@60 is the default; w, h and fps= choose another format
        win.scene = self              # required: bind the manim Scene to the window
        win.play(Text("hi", color=YELLOW).to_edge(UP), run_time=0.5)
        win.play(Create(Square(color=BLUE)), run_time=1.0)
        win.play(Wait(0.5))
        win.close()                   # required: otherwise nothing is flushed / the run may not exit

# Offline render (no window, fastest, best for scripts/CI)
from real_time_manim.record import fast_record_scene
fast_record_scene(MyScene, "out.mp4")
```

## 2. What RTM is

- Package `real-time-manim`; import name `real_time_manim`; version `2.0.14` (`pyproject.toml`).
- A **Vulkan real-time rendering backend** for ManimCE. Not a Manim fork: it **drives** ManimCE's
  `Mobject`/`VMobject`/`Animation` data model.
- **Bundles ManimCE 0.21.0** (`real_time_manim/manim/`, `MANIM_BUNDLE_VERSION`). `import
  real_time_manim` re-exports the whole ManimCE namespace.
- **No `manim` CLI**. pip library + Python API only.
- Python `>=3.11`. Windows 10/11 works out of the box; macOS needs a native lib build first
  ([`setup.md`](setup.md) §2); Linux needs X11 or XWayland.

## 3. What is different from ManimCE

Every row is a place where a ManimCE habit produces a wrong or silent result. Read it before writing
your first line.

| ManimCE habit | What RTM does instead | Consequence if ignored |
| --- | --- | --- |
| `manim scene.py Scene` CLI | **no CLI**: a `Scene` subclass + `MLWindow` + a recorder call | nothing renders |
| `self.play(...)` | `win.play(...)` drives the frame loop; `self.play` only works in scenes that wire it (`self.play = win.play`) | the animation is scheduled and never drawn |
| `self.add(X)` then `self.play(X.animate...)` | adding is fine, but a *bare* `Mobject` cannot be the argument of `play` | `play()` warns and drops it; wrap in `Create`/`FadeIn`/`Write` |
| `Scene.render()` writes the file | RTM never calls `render()`: it runs `setup()` → `construct()` → `tear_down()`, and the **recorder** owns the encoder | a missing `win.close()` leaves an empty or absent file |
| one `play` = a queue of animations | **one `play` = one parallel timeline**; sequence with `Succession` / `LaggedStart` | later animations start at the same instant |
| output size from `config` | `MLWindow(w, h, fps=...)` owns it; the **scene's own** size wins unless the recorder is told (`fast_record_scene(width=, height=, fps=)`) | a size request that the scene overrides looks ignored |
| 16:9 always | any even 320–7680 px side; `config.frame_width = 8 * w / h` | `to_edge`/`to_corner` land where CE puts them **only** if this rule is kept |
| `MathTex` compiles with LaTeX | `MathTex`/`Typst` route to the **in-process Typst** backend (no LaTeX install); `Tex` still needs LaTeX | a missing `typst` turns formulas into an error, not a fallback |
| visible recording = the output | a visible window is sized by the **window manager**; the recorder scales the real drawable back | a size the screen cannot hold needs `hidden=True` |
| more `jobs` = faster | `jobs="auto"` only splits at ≥ 480 frames (~8 s); below that the probe makes it **slower** | 4 s clips lose 10–60 % with `jobs` |
| default 1080p budget is fine | native per-frame budgets scale with the surface (`native/rtm_budget.h`); the 1080p constants are the floor | dense Surfaces above 1080p are safe, but only 1080p60 output is byte-checked |

## 4. Rules and constraints

| Rule | Value | Notes |
| --- | --- | --- |
| One window per process | each `Scene` creates its own `MLWindow` | no global window; `win.scene = self` is a required binding |
| Teardown | call `win.close()` | without it nothing is flushed and the run may not exit |
| Import order | `import real_time_manim` first | importing `manim` first makes RTM use that external copy instead of the bundle (`RuntimeWarning`) |
| Output format | 1920×1080@60 by default | any even 320–7680 px side, area ≤ 33.2 Mpx, integer 1–240 fps (`output_format.py`); the manim frame becomes `8 * w / h` |
| Who owns the format | the scene's `MLWindow(w, h, fps=)` | a recorder overrides it only when the caller names `width=`/`height=`/`fps=` (or `RTM_RESOLUTION`/`RTM_FPS`) |
| Unsupported values | one warning, or a named error | a legal but untested pair prints `[rtm] ... is outside the tested ...`; an absurd one raises `OutputFormatError` naming the rule |
| Byte-checked baseline | 1080p60 only | `tests/output_baselines.py` freezes four md5s; other sizes/rates are covered by the matrices in `RESOLUTION_PLAN.md` §8 |
| Runtime deps | see `pyproject.toml` | a Vulkan GPU + driver; `ffmpeg` on `PATH` for recording only |

## 5. Entry points

| Symbol | import | Notes |
| --- | --- | --- |
| All ManimCE classes (`Scene`/`Square`/`Create`/colors/rate funcs/…) | `from real_time_manim import ...` | full namespace at top level |
| `MLWindow` | `from real_time_manim import MLWindow` or `from real_time_manim.vulkan_bind import MLWindow` | lazy export; `vulkan_bind` is the legacy entry |
| Animations/shapes/utils (`Create`/`Wait`/`Square`/`ORIGIN`…) | `from real_time_manim.vulkan_bind import ...` | `vulkan_bind` re-exports common symbols |
| `fast_record_scene` / `record_scene` | `from real_time_manim.record import ...` | also lazily available at top level |
| `FrameServer` | `from real_time_manim.frames import FrameServer` | arbitrary-frame export |
| `FramePreview` | `from real_time_manim.preview import FramePreview` | frame-scrub preview (slider) |
| `MeshBatch` / `MeshGroup` | `from real_time_manim import MeshBatch, MeshGroup` | depth-tested quads; attach with `win.set_mesh(mesh)` |
| `Timeline` | `from real_time_manim.timeline import Timeline` | schedule mode (record first, render later) |
| `Typst` / `TypstMath` / `MathTypst` | `from real_time_manim import Typst, TypstMath` | Typst typesetting |
| RTM rate functions | `from real_time_manim import rate_functions` (module) | shadows the ManimCE export of the same name |

## 6. Execution modes

| Use case | API | Traits |
| --- | --- | --- |
| Offline render (batch/CI/scripts) | `fast_record_scene(SceneCls, out)` | hidden window, framebuffer readback → ffmpeg; fastest. `width=`/`height=`/`fps=` pin the format; omitted, the scene decides |
| Real-time render (interactive) | `record_scene(SceneCls, out)` | visible window + background capture thread; same format rule |
| Live preview | run `MLWindow(...)` directly | watch the animation on screen |
| Arbitrary-frame export | `FrameServer` | per-frame PNGs, O(1) per frame |
| Frame-scrub preview | `FramePreview` | slider, frame-exact seeks |
| Count / slice | `count_only=True` / `segment=(start, end)` | no encode; a frame count, or a BMP directory |

## 7. Mental model

- **Data model = ManimCE**: `Mobject`/`VMobject`/`Animation` are the single source of truth; RTM only
  rasterizes them to Vulkan.
- **Two drivers**: `win.play(*anims, run_time=..., subcaption=...)` for the per-frame real-time
  render (`window/play.py`), and schedule mode (`_schedule_mode=True`), where `play()` only **records**
  onto a timeline and `build_timeline()` evaluates any frame on demand (`timeline.py`).
- **Paint order**: document order by default; `z_index` participates; under `ThreeDCamera` mobjects are
  re-sorted by camera-space depth; `Camera(use_z_index=False)` disables the z sort.
- **Static layer**: a hidden fast record bakes each play's unchanging roots into one texture
  (`#85`); `RTM_NO_STATIC_LAYER=1` opts out and reproduces an older build bit-for-bit.
- **Custom-camera fallback**: a camera overriding `capture_mobjects`/`get_frame` (and not one of the
  handled `MovingCamera`/`ThreeDCamera`/…) falls back to per-frame full-screen rasterization —
  correct but slow.
- **First formula render blocks**: `MathTex`/`Tex`/`Typst` compile synchronously at construction
  (~1–2 s cold). A **visible** window shows a "compiling formula" popup; hidden runs stay silent.
- **Param-table semantics** (inherited from `zh_CN`): `能填` = allowed; `不建议` = allowed but
  discouraged; `不接线 / 未接线` = RTM ignores it.

## 8. Caches

Three layers, cleared differently. All are transparent; the only thing to remember is that
`cleanup=True` (the recorder default) throws the on-disk part away after every render.

| cache | key | storage | saves | clear / opt out |
| --- | --- | --- | --- | --- |
| LaTeX / Typst formulas | content hash | `media/Tex` + `tex_cache/` | recompiling math | `clear_tex_cache()` (`dry_run=True` to preview); `restore_tex_cache` / `save_tex_cache` for a stash |
| **text → SVG** (Pango) | sha256 of text + font + size + colour + `t2c/t2f/t2s/t2w` + line spacing + ligatures | `media/texts/<hash>.svg` | Pango layout (~2 ms/string) | `clear_media()`; `cleanup=True` deletes `media/` after every render |
| parsed SVG → mobjects | `SVG_HASH_TO_MOB_MAP`, keyed on class/config/file | process memory | `svgelements` parse + one `VMobjectFromSVGPath` per glyph (4–20 ms/string) | process exit; `Text(use_svg_cache=False)` per object |
| glyph triangles (runtime) | `Text._rtm_text_tri_cache` | mobject dict | per-frame CPU bezier fill/scanline AA for translation-only text | non-translation/style/progress/camera change falls back; rebuilt on next eligible root |
| dense Surface batch | `root._rtm_fast_surface`, `root._rtm_shared_face_points` | mobject dict | per-face painter work on opaque dense `Surface` | face count/identity/probe change; `RTM_FAST_SURFACE=0` opts out |

`Text` caches by default, FIFO-capped at 256 entries, and only stores from the **second** build of a
string — one-off strings (`DecimalNumber` values) pay nothing extra; repeated labels build ~2.5×
faster (18 ms vs 36 ms for 50 chars). `clear_tex_cache` only touches `media/Tex`; text SVGs live in
`media/texts` and need `clear_media()`.

## 9. File map

| File | Covers |
| --- | --- |
| `setup.md` | the machine before the scene: install per platform, display/Xvfb, GPU pick, ffmpeg/encoders, fonts, math, env vars, container recipe, setup symptom→fix |
| `debug.md` | looking at what you produced: still / contact sheet / slider / `count_only` / `segment`, seek semantics, env-gated traces, parity metrics, visual symptom catalogue |
| `perf.md` | what is fast and when tuning pays: `jobs` below 8 s, mesh vs painter, the image/text cost model, `RTM_DIAGNOSTICS` |
| `runbook.md` | **prompt → finished MP4**: preflight/storyboard, working with the person, scaffold, beat sheet, HUD numbers, QA thresholds, delivery |
| `filmcraft.md` | why the runbook's numbers are what they are: palette, typography, beat timing, 3D presentation, stills QA, failure modes |
| `style.md` | the 3b1b style spec: canvas, colour, fonts, layout, timelines, motion, 3D material, ship gates |
| `patterns.md` | copy-pasteable `construct()` recipes: skeletons, updaters, camera moves, 3D, graphs, tables |
| `gotchas.md` | cross-domain pitfalls, organised by error text |
| `runtime.md` | install, run, `MLWindow`, recording, arbitrary frames, `Timeline` |
| `scene-camera.md` | scene lifecycle, play/wait, add-to-screen, sections/audio, dedicated scenes, cameras, config |
| `mobject.md` | construction/containers, placement, measurement, transforms, style, copy, `.animate`, updaters, `ValueTracker` |
| `animation-transform.md` | create/erase, transforms, matching transforms, emphasis, grow, fade |
| `animation-motion.md` | move/rotate, wait/rate, grouping, common params, updater animations, text/number |
| `geometry.md` | shapes, lines/arrows, tips, polygons, annotations, labels, boolean ops, `VMobject` style |
| `text.md` | `Text`, LaTeX, fragments, Typst, code, numbers, matrices, tables, images/SVG, braces |
| `coords-charts.md` | `NumberLine`, `Axes`, conversion, planes, curves, area, polar/3D, `BarChart`, probability, ticks |
| `three-d.md` | 3D primitives, surfaces, polyhedra, 3D utils, `ThreeDCamera` |
| `graph-vector.md` | `Graph`/`DiGraph`, vector fields, streamlines |
| `utils.md` | colours, rate functions, direction constants, vector/geometry utils, path/sequence utils |

## 10. Human manual map

This folder is a reformat, not the manual. For prose, a full argument table or a sample clip, the
human page is the source — `en_US/` mirrors `zh_CN/`:

| You are reading | Human manual folder |
| --- | --- |
| `setup.md`, `runtime.md`, `debug.md` | `00-Getting-Started/` · `00-新手入门/` |
| `scene-camera.md` | `01-Scenes-and-Cameras/` · `01-场景与相机/` |
| `mobject.md` | `02-Mobjects/` · `02-Mobject通用/` |
| `animation-transform.md`, `animation-motion.md` | `03-Animations/` · `03-动画/` |
| `geometry.md`, `text.md` | `04-Shapes-and-Text/` · `04-图形与文本/` |
| `coords-charts.md` | `05-Coordinates-and-Plots/` · `05-坐标系与图表/` |
| `three-d.md` | `06-Three-Dimensional/` · `06-三维/` |
| `graph-vector.md` | `07-Graphs-and-Vector-Fields/` · `07-图论与向量场/` |
| `utils.md` | `08-Utilities/` · `08-工具/` |
| `perf.md`, `filmcraft.md`, `style.md` | not in the manual: `perf.md` → GitHub wiki 08/09, `style.md` → repo-root `rtm-style-spec.md`, `filmcraft.md` → measured on the reference film |

Read the section for the symbol you are about to call, not the page top to bottom.

## 11. Entry schema (uniform across this folder)

```text
### `Name`
```python
<exact signature, verbatim from source / zh_CN>
```
- `ret`: return value (type + key methods)
- `args`:
  - `name: type = default` — meaning / constraint (range, required?, RTM deviation)
- `notes`:
  - pitfalls, RTM-specific behavior, differences from CE
- `errs`:
  - `ErrorType: "raw message"` — cause → fix
- `see`: ../zh_CN/<path>.md
- `eg`: (optional) ≤6-line minimal snippet
```

Conventions: **write everything in English**; keep identifiers/code/error strings verbatim; no
marketing prose; if a detail is unknown, omit it or mark `TODO` — **do not invent**.
