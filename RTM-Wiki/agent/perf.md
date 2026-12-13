# perf — what is fast, what is not, and when tuning pays

> scope: the decisions that change a render's wall clock — default vs tuned, `jobs`, mesh vs painter,
> the image/text cost models — plus how to measure the machine you are on and where the human pages
> go deeper. Read this before adding `jobs=`, before "optimising" a 4-second clip, and when a scene
> renders slower than it should.
> src: `scripts/bench/` (the harness behind every number here), GitHub wiki page
> `09 Performance by Scene Type` and `08 Caching, Performance & Limits`.

## 1. Tune nothing first

`fast_record_scene(scene, out)` is already the fastest configuration for any clip under ~8 s. The
only knob that changes wall clock is frame parallelism (`RTM_JOBS` / `jobs=`), and it needs length to
pay: `jobs="auto"` probes the scene first (an extra window bring-up) and refuses to split below
**480 frames = 8 s at 60 fps**. Below that it is **7 % slower** than the default.

| Clip length | `jobs="auto"` | What to do |
| --- | --- | --- |
| < 8 s | probe cost, no split → slower | leave `jobs` alone |
| ≥ 8 s, one scene | splits across `min(4, cpus−1)` | `jobs="auto"` |
| any, `count_only=True` / `segment=` / `hidden=False` | never parallelises | — |

The second thing worth knowing is that **the encoder is often the floor**: on a fast CPU, Cairo
(ManimCE) can beat RTM's readback+encode path on nearly-empty scenes (text/static). RTM is fastest
where the GPU does the work (images, dense vector, mesh); it is not "N× faster" on everything.

## 2. The measured shape of it

One machine, 1080p60, RTM default vs ManimCE default, ratio = **CE ÷ RTM** (above 1 = RTM faster):

| Workload | RTM | ManimCE | CE ÷ RTM |
| --- | ---: | ---: | ---: |
| 120 rotating squares + 2 labels (4 s) | 14 ms/f | 30 ms/f | 2.1× |
| 800 rotating circles (4 s) | 19 ms/f | 108 ms/f | 5.7× |
| 10 labels with updaters (4 s) | 14 ms/f | 26 ms/f | 1.8× |
| 1,200 static squares + one rotor (4 s) | 10 ms/f | 20 ms/f | 2.0× |
| 1600×900 image, slow growth (4 s) | 10 ms/f | 140 ms/f | 14× |
| same + 480×270 alpha scrim | 10 ms/f | 252 ms/f | 25× |
| 800 rotating circles (**20 s**) | 18 ms/f → **13** with `jobs="auto"` | 108 ms/f | 6.0× → **8.1×** |
| 9,800-face surface — painter (60 frames) | 376 ms/f | 2,350 ms/f | 6.3× |
| same geometry — `MeshBatch` | **1.4 ms/f** | 2,350 ms/f | ~1,680× |

Rules that follow, in the order they matter to scene design:

1. **Thousands of faces → mesh, not painter.** `MeshBatch` / `Mobject.from_surface` hands the
   geometry to the GPU depth buffer; the painter fills polygons on the CPU. This is the largest
   single decision in the table (~268× between the two RTM rows).
2. **Images are cheap once uploaded.** A texture is scaled on the GPU; a growing image costs the
   same as a still one. ManimCE re-rasterises it on the CPU every frame.
3. **Text and static scenes are dominated by readback + encode**, so their ratio is a property of the
   machine, not of RTM — on an M4 Air they run at 0.58–0.77× of CE. Do not promise a speedup there.
4. **Ratios travel, absolute times do not.** These are one laptop (Core Ultra 7 356H, Arc iGPU,
   Linux); a different GPU or CPU moves every absolute number. Re-measure before quoting one.

The full four-configuration table (default/best per engine, with the settings spelled out) and the
other machines — macOS M4, the Windows 2.0.12 reference, the earlier XWayland run — are on the GitHub
wiki page `09 Performance by Scene Type`.

## 3. Measure the machine you are on

```bash
RTM_DIAGNOSTICS=1 python my_film.py 2>&1 | grep "\[rtm\] play"
```

```
[rtm] play 1: 240f 3.57s | render=13.3ms write=1.6ms static=off mesh=0v tex_uploads=0 post=off
```

| Field | What it tells you |
| --- | --- |
| `render` | evaluate + paint + tick — the part RTM controls |
| `write` | readback + pipe into the encoder — the floor; if this dominates, the encoder is the limit, not the renderer |
| `static=on/off` | whether the play's unchanging roots were baked once. `off` on a mostly-static scene means something it could have frozen moves |
| `mesh` | mesh vertices submitted; 0 means the painter path |
| `tex_uploads` | new image/text textures this play; a number that stays > 0 every play means text or an image is being rebuilt per frame (cache miss), not reused |
| `post` | the post-processing chain is on |

Cheaper than a render: `fast_record_scene(..., count_only=True)` counts frames without drawing
(prints `[FastRecord] Count: N`), and `segment=(start, end)` captures one stretch to BMPs. Both are
in `debug.md`.

## 4. A render is slower than the table says

| Symptom | Check | Fix |
| --- | --- | --- |
| every frame uniformly slow | `[rtm] Vulkan device …` in stderr | wrong GPU picked — `RTM_VULKAN_DEVICE` (`setup.md` §4) |
| `write` ≫ `render` | encoder on the same CPU | `RTM_VIDEO_ENCODER` hardware encoder, or accept it |
| `static=off` on a still-looking scene | an updater moving a root, or `RTM_NO_STATIC_LAYER=1` left set | remove the updater; unset the variable |
| `tex_uploads` > 0 every play | `Text`/`ImageMobject` rebuilt per frame | build once, animate with `.animate`/updaters on the same object |
| a 9,800-face `Surface` at ~0.4 s/frame | painter path | `MeshBatch.from_surface` / `Mobject.from_surface` |
| a long clip slower than `ms/f × frames` suggests | `jobs` unset | `jobs="auto"` (only ≥ 480 frames) |

## 5. Where to look deeper

- GitHub wiki **09 Performance by Scene Type** — the four-configuration table, the settings behind
  each column, and the Windows / M4 / earlier-Linux runs. Quote the row and the machine, never one
  multiplier.
- GitHub wiki **08 Caching, Performance & Limits** — the three cache layers and what each saves
  (`README.md` §8 has the agent-sized version).
- `scripts/bench/` + its `README.md` — the exact scenes and the interleaved runner, so a number can
  be reproduced on another machine.
- Human manual: `RTM-Wiki/en_US/` mirrors `RTM-Wiki/zh_CN/` (the source of truth). The performance
  pages are wiki-only, not in the manual.
