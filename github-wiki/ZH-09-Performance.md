> [English](09-Performance) · **简体中文** · [繁體中文](TW-09-Performance) · [日本語](JA-09-Performance) · [한국어](KO-09-Performance) · [हिन्दी](HI-09-Performance) · [Español](ES-09-Performance) · [Português](PT-09-Performance) · [Français](FR-09-Performance) · [Deutsch](DE-09-Performance) · [Русский](RU-09-Performance)

# 09 场景类型性能基准

RTM 的加速不是固定倍数。9,800 个曲面片和 10 行文字压的是完全不同的链路，和 ManimCE、ManimGL 的差距取决于哪一段是瓶颈。这一页给出三台机器上的测量：**主表是最新一次完整测量**（2026-12-25，Linux 笔记本），同时比较 RTM、ManimCE、ManimGL 三个引擎，以及每个引擎的默认与实测最优配置。后面依次是 2026-12-25 Windows 远程全量测试、同一台机器更早的 XWayland 会话、无风扇 Apple M4 Air，以及 Windows/Arc 参考表（RTM 2.0.12）——这些历史测量只含 ManimCE，保留以便对照。每张表都写明是谁除以谁。

## RTM vs. ManimCE vs. ManimGL

2026-12-25 在 Linux/X11（`DISPLAY=:1`，16 核、Intel PTL 核显、硬件 OpenGL）、Python 3.14.10、ffmpeg 9.0.2、
`real-time-manim` 2.0.14（PR #239 代码：native 索引化 `Surface` 填充 + `LINE_LIST` 线框、native `AddQuadMesh`、4x MSAA、
纯平移文字字形三角缓存 `AddPaintTriangles`）、ManimCE 0.21.0（Cairo）、ManimGL 1.7.2 上测得。同一场景各配置交替背靠背执行；4 秒行取 2 次中位数，
20 秒行 1 次，曲面行为三个引擎各自 **60 帧完整录制**（构建 + 渲染 + 编码写文件，排除模块 import）的 3 次中位数。

| 场景类型 | 负载 | RTM 默认（最优） | ManimCE 默认 | ManimCE 最优 | ManimGL 默认 | ManimGL 最优 | 默认加速比<br>（CE ÷ RTM · MGL ÷ RTM） | 最优加速比<br>（CE ÷ RTM · MGL ÷ RTM） |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 矢量图元 | 120 个旋转方块 + 2 行标签（4 s） | **2.28 s** · 9.5 ms/帧（最优 2.28） | 6.84 s · 28.5 ms/帧 | 6.79 s · 28.3 ms/帧 | 4.74 s · 19.7 ms/帧 | 4.21 s · 17.6 ms/帧 | **CE 3.0×** · MGL 2.1× | **CE 3.0×** · MGL 1.9× |
| 密集矢量 | 800 个旋转圆（4 s） | **3.51 s** · 14.6 ms/帧（最优 3.51） | 24.78 s · 103.2 ms/帧 | 24.55 s · 102.3 ms/帧 | 13.20 s · 55.0 ms/帧 | 13.16 s · 54.8 ms/帧 | **CE 7.1×** · MGL 3.8× | **CE 7.0×** · MGL 3.8× |
| 文字 | 10 行带 updater 的标签（4 s） | **1.78 s** · 7.4 ms/帧（最优 1.78） | 5.02 s · 20.9 ms/帧 | 5.02 s · 20.9 ms/帧 | 3.06 s · 12.8 ms/帧 | 2.83 s · 11.8 ms/帧 | **CE 2.8×** · MGL 1.7× | **CE 2.8×** · MGL 1.6× |
| 静态背景 | 1,200 个方块 + 8 行标签，一个转子（4 s） | **1.73 s** · 7.2 ms/帧（最优 1.73） | 3.79 s · 15.8 ms/帧 | 3.79 s · 15.8 ms/帧 | 8.89 s · 37.0 ms/帧 | 8.54 s · 35.6 ms/帧 | **CE 2.2×** · MGL 5.1× | **CE 2.2×** · MGL 4.9× |
| 图片 | 1600×900 静图，缓慢放大（4 s） | **1.58 s** · 6.6 ms/帧（最优 1.58） | 32.26 s · 134.4 ms/帧 | 32.05 s · 133.5 ms/帧 | 2.19 s · 9.1 ms/帧 | 2.05 s · 8.5 ms/帧 | **CE 20.5×** · MGL 1.4× | **CE 20.4×** · MGL 1.3× |
| 图片 + 蒙版 | 图片 + 480×270 alpha 蒙版（4 s） | **1.55 s** · 6.4 ms/帧（最优 1.55） | 57.76 s · 240.7 ms/帧 | 57.67 s · 240.3 ms/帧 | 2.28 s · 9.5 ms/帧 | 1.97 s · 8.2 ms/帧 | **CE 37.4×** · MGL 1.5× | **CE 37.3×** · MGL 1.3× |
| **长片段 · 密集矢量** | 800 个旋转圆（**20 s，1,200 帧**） | **16.25 s** · 13.5 ms/帧（最优 **12.90 s** jobs4） | 122.48 s · 102.1 ms/帧 | 120.93 s · 100.8 ms/帧 | 56.85 s · 47.4 ms/帧 | 56.85 s · 47.4 ms/帧 | **CE 7.5×** · MGL 3.5× | **CE 9.4×** · MGL 4.4× |
| 密集曲面 — 默认（自动 GPU） | 9,800 面，60 帧 | **0.64 s** · 10.7 ms/帧（最优 **0.46 s** vf23） | 134.09 s · 2.23 s/帧 | 134.09 s | 0.832 s · 13.9 ms/帧 | 0.721 s · 12.0 ms/帧 | **CE 209.5×** · MGL 1.3× | **CE 291.5×** · MGL 1.6× |
| 密集曲面 — `MeshBatch` | 同样几何，走 `MeshBatch` | **0.67 s** · 11.2 ms/帧（最优 **0.44 s** vf23） | 134.09 s · 2.23 s/帧 | 134.09 s | 0.832 s* · 13.9 ms/帧* | 0.721 s* · 12.0 ms/帧* | **CE 200.1×** · MGL 1.2×* | **CE 304.8×** · MGL 1.6×* |

### 各列分别是什么

| 列 | 具体设置 |
| --- | --- |
| **RTM 默认（最优）** | `fast_record_scene(scene, out)`：隐藏窗口、单进程、`crf 18`、静态层烘焙开启。最优加入 `RTM_JOBS=auto/4`（本轮只有 20 秒行 `RTM_JOBS=4` 获胜：12.90 s 对比默认 16.25 s；4 秒行单进程默认更快）以及曲面行的 `RTM_VIDEO_PRESET=veryfast RTM_VIDEO_CRF=23`（默认 Surface 0.46 s、MeshBatch 0.44 s）。 |
| **ManimCE 默认** | Cairo 渲染器、1920×1080@60、`max_inflight_encoders=1`、`crf 23`（CE 硬编码）。 |
| **ManimCE 最优** | 同一渲染加 `CE_INFLIGHT=8`（`config.max_inflight_encoders`）——CE 唯一墙钟旋钮；本轮没有跑赢默认。 |
| **ManimGL 默认** | ManimGL 1.7.2 在 1920×1080@60 下的默认设置。 |
| **ManimGL 最优** | 在 ManimGL 默认、`libx264rgb` + `pixel_format=rgb32`、`ffmpeg -preset veryfast` 三者中取最快；本轮每个计时行都是 `veryfast` 最快。 |

### 两个加速比列怎么读

- 每个比例永远是 **对照引擎 ÷ RTM**：第 7 列比较各引擎默认与 RTM 默认，第 8 列比较各引擎最优与 RTM 最优；大于 1 表示 RTM 更快。各引擎格子里的秒数是该配置的墙钟时间。
- **4 秒片段上调参对 RTM 基本没有收益。** `RTM_JOBS=auto` 先 probe 并只在 ≥480 帧拆分，`RTM_JOBS=4` 在 4 秒行都更慢；20 秒行 `RTM_JOBS=4` 获胜（12.90 s vs 默认 16.25 s）。
- **ManimCE 的旋钮本轮没有获胜。** `CE_INFLIGHT=8` 在噪声内或略慢，CE 默认 = 最优。
- **曲面两行三个引擎都用完整 60 帧片段墙钟时间**：构建 + 渲染 + 编码写文件，排除模块 import，3 次中位数，同一套 harness。RTM 默认 Surface 0.64 s（`[0.64, 0.64, 0.67]`），`veryfast+crf23` 0.46 s；MeshBatch 0.67 s（vf23 0.44 s）；legacy painter 75.94 s。ManimGL Surface 是 3 次完整 60 帧录制：default 0.832 s、fast 0.789 s、vf 最快 **0.721 s**。CE 是一次完整 `manim -qh` 60 帧（134.09 s）。RTM 自动路径保留逐角光照和描边，所以同档默认对比为 0.64 s vs MGL 0.832 s、CE 134.09 s。
- **ManimGL 没有 `MeshBatch` 对应实现。** 第二行曲面把同几何 ManimGL `Surface` 实测代入并标 `*`。RTM 的索引化填充 + 线段批处理保留相同可见填充和描边；`veryfast+crf23` 与 ManimGL `veryfast` 的编码档一致。

## 怎么读这张表

- **对 ManimCE，图片收益最大：20.5×，叠蒙版后 37.4×**（32.26 s → 1.58 s、57.76 s → 1.55 s）。纹理只上传一次，之后由 GPU 缩放；ManimCE 的 Cairo 路径每帧在 CPU 上重画并缩放。对 ManimGL，图片行 RTM 默认快 1.4×、最优快 1.3×。
- **密集 3D 现在端到端快于两个对手。** 9,800 面旋转 `Surface` 的完整 60 帧录制 RTM 默认 **0.64 s**（10.7 ms/帧），对比 ManimGL 默认 0.832 s / 最优 0.721 s、ManimCE 134.09 s。同编码档下 RTM `veryfast+crf23` 只需 **0.46 s**（快于 MGL 最优 0.721 s 1.6×）。显式 `MeshBatch` 走 `AddQuadMesh`，默认 0.67 s / vf23 0.44 s。旧 legacy painter 仅作为回退参考（75.94 s）。
- **矢量随 GPU 缩放，文字和静态受编码限制。** RTM 在矢量（CE 3.0×、MGL 默认 2.1×）、密集矢量（CE 7.1×、MGL 3.8×）以及文字/静态对 CE（2.8×/2.2×）、对 MGL（默认 1.7×/5.1×）都领先。这些比例与负载和机器强相关——下面 M4 Air 上文字/静态对 CE 只有 0.77×/0.58×，因为画面很轻时快 CPU 能跑赢 GPU 录制链路。
- **单一“RTM 快 N 倍”会误导。** README 的 1.9–2.8× 是混合 15 秒场景的范围；引用时请给出具体行、配置和机器。

## Windows 远程全量三引擎测试（2026-12-25，RTM 2.0.14 / PR #239）

在可用的 Windows 11 远程机器上另跑了一次完整公平测试（AMD Ryzen 16 核 CPU、AMD Radeon 集显 + NVIDIA RTX 5080、Python 3.12.2、ffmpeg 9.0.2）：耗时 1404.9 s，**0 errors（`DONE_OK`）**。RTM 默认自动设备选择使用独显 Vulkan（RTX 5080）；ManimGL 的 standalone OpenGL 默认使用 AMD Radeon 集显。另用 `RTM_VULKAN_DEVICE=integrated`（与 ManimGL 同 AMD 集显）单独复测曲面行：RTM Surface 默认约 0.67 s（0.66–0.70）、vf23 0.60–0.61 s、MeshBatch 0.50–0.52 s、MeshBatch vf23 0.42–0.43 s；ManimGL 默认 0.685–0.708 s / vf 0.671–0.696 s——同一 GPU 下 RTM 曲面仍全部更快。

| 行 | RTM 默认 | CE 默认 | CE 最优 | MGL 默认 | MGL 最优 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 矢量（4 s） | **1.805 s** | 5.285 s | 5.285 s | 3.133 s | 2.954 s |
| 密集矢量（4 s） | **3.800 s** | 19.880 s | 20.200 s | 9.645 s | 9.634 s |
| 文字（4 s） | **2.020 s** | 3.990 s | 3.960 s | 2.447 s | 2.367 s |
| 静态（4 s） | **1.500 s** | 2.825 s | 2.930 s | 5.469 s | 5.487 s |
| 图片（4 s） | **1.020 s** | 27.735 s | 27.760 s | 1.815 s | 1.641 s |
| 图片 + 蒙版（4 s） | **1.005 s** | 51.900 s | 51.825 s | 1.894 s | 1.769 s |
| 20 s heavy | **16.640 s**（最优 11.360） | 97.430 s | 97.620 s | 43.237 s | 43.191 s |
| Surface 默认（60 帧） | **0.580 s**（vf23 0.500） | 118.530 s | — | 0.707 s | 0.677 s |
| MeshBatch（60 帧） | **0.500 s**（vf23 0.410） | 118.530 s | — | 0.707 s* | 0.677 s* |

Windows 上 `RTM_JOBS=auto/4` 的 FrameServer probe 与 worker 都走离屏 headless 路径；Windows 默认 MSAA 改为 4x（与 Linux/macOS 一致），可用 `RTM_MSAA` 覆盖。原始日志/结果保存在桌面 `RTM-Bench-Results/final-20261225-windows`。

## Windows 同 GPU 全量三引擎测试（2026-12-26，AMD Radeon 集显）

在同一台 Windows 11 远程机器上再跑一次完整公平测试，并强制 RTM Vulkan 使用 AMD Radeon 集显
（`RTM_VULKAN_DEVICE=integrated`），与 ManimGL standalone OpenGL 使用同一块 GPU：耗时 **1429.5 s，0 errors
（`DONE_OK`）**。这是严格的同 GPU 对比，包含本次新增的纯平移字形三角缓存快速路径（`AddPaintTriangles` +
`CheckPaintTriangleBatch`，不满足条件时自动回退原有的 bezier 逐字形路径）。原始日志和结果保存在桌面
`RTM-Bench-Results/final-20261226-windows-samegpu`。

| 行 | RTM 默认 | RTM 最优 | CE 默认 | CE 最优 | MGL 默认 | MGL 最优 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 矢量（4 s） | **2.775 s** | 2.775 s | 5.205 s | 5.205 s | 3.101 s | 2.910 s |
| 密集矢量（4 s） | **4.790 s** | **4.200 s** | 19.915 s | 19.915 s | 9.514 s | 9.466 s |
| 文字（4 s） | **2.240 s** | 2.240 s | 3.980 s | 3.980 s | 2.385 s | 2.319 s |
| 静态（4 s） | **2.130 s** | 2.130 s | 2.805 s | 2.805 s | 5.434 s | 5.374 s |
| 图片（4 s） | **1.575 s** | **1.565 s** | 27.740 s | 27.740 s | 1.801 s | 1.589 s |
| 图片 + 蒙版（4 s） | **1.705 s** | **1.675 s** | 52.140 s | 51.800 s | 1.833 s | 1.674 s |
| 20 s heavy | **22.080 s** | **12.240 s** | 98.010 s | 98.010 s | 41.728 s | 41.728 s |
| Surface 默认（60 帧） | **0.680 s**（vf23 0.600） | **0.600 s** | 118.630 s | — | 0.692 s | 0.675 s |
| MeshBatch（60 帧） | **0.500 s**（vf23 0.440） | **0.440 s** | 118.630 s | — | 0.692 s* | 0.675 s* |

怎么读：

- **严格同 GPU 的文字行现在默认和最优都最快。** RTM 默认 2.240 s 快于 ManimCE 3.980 s（1.78×）、ManimGL 默认
  2.385 s（1.06×）和 ManimGL 最优 2.319 s（1.04×）；上一次同 GPU 测试 RTM 文字为 2.910 s（慢于 ManimGL 的
  2.38–2.46 s）。首个可缓存根会付一次性 earcut 展平成本（10 行标签约 30–40 ms），之后每帧每个 Text 根只提交
  一个缓存三角形批次；发生非平移动画、样式变化、逐字形进度/透明度变化，或 DLL 没有新导出时，自动回退到原来的
  逐字形 bezier 路径。
- **矢量、密集矢量、静态、图片和 20 s heavy 行的默认与最优都最快。** 本次最优对最优加速比为：CE 1.88× / MGL 1.05×
  （矢量）、CE 4.74× / MGL 2.25×（密集矢量）、CE 1.78× / MGL 1.04×（文字）、CE 1.32× / MGL 2.52×（静态）、
  CE 17.7× / MGL 1.02×（图片）、CE 8.0× / MGL 3.4×（heavy 20 s）。
- **图片 + 蒙版的最优对最优在 1 ms 内打平**（RTM 最优 1.675 s vs ManimGL vf 1.674 s；RTM 默认 1.705 s 以 1.08×
  快于 ManimGL 默认 1.833 s；CE 慢 30.6×/30.9×）。ManimGL 该行 `vf` 在 1.654–1.694 s 间波动。
- **曲面两条轴都保持领先**：RTM 默认 0.680 s 快于 ManimGL 默认 0.692 s；RTM `veryfast+crf23` 0.600 s 以 1.13×
  快于 ManimGL 最优 `vf` 0.675 s；MeshBatch 为 0.500 s / vf23 0.440 s，CE 118.63 s。本次 RTM 默认比 ManimGL
  更快的 `vf` 编码档慢 5 ms，但默认对默认获胜。

## 更早一次 Linux/XWayland 测量（2026-12-08，同一台机器，仅 ManimCE）

主表之所以没有「编码器」这一项警告，是因为那一次已经付过学费。当时编码还是同步的，4 秒片段每帧有
7–9 ms 花在等 `ffmpeg.stdin.write` 上，轻负载两行只有 1.09×（文字）和 1.33×（静态），而不是后来的
~1.8–2.0×。把编码和下一帧渲染重叠（`perf/linux-pipe-overlap`，#105）之后这个地板才消失。同一次
测量还留下了 painter 的基线（向量化光照之前 1,586 ms/帧；CE 走 `-qh` 是 2,277 ms/帧，60 帧共
136–137 秒）。它的原始数字（矢量 18、密集 76、文字 15、静态 9、图片 8、蒙版 8 ms/帧；旧 painter
1,586 ms/帧；mesh 1.4 ms/帧）与旧 painter 测量同一量级。

那次还记下一条依赖问题：ManimCE 0.21 的图片路径调用 `PIL.Image.fromarray(..., mode=...)`，Pillow 13
移除了这个参数，所以 CE 的图片两行在任何系统上都会失败；harness 给 CE 侧固定 Pillow 11.3.0。RTM
不受影响——Pillow 只用于关键帧和预览滑条。

## 第二台机器：macOS M4（默认设置，历史测量，仅 ManimCE）

同一套脚本（`scripts/bench/`）、同样的负载，2026-12-03 在 MacBook Air M4 上测得（10 核 CPU、10 核 GPU、16 GB、无风扇、电池供电），macOS 27.3、MoltenVK 1.4.2、Python 3.12。这些数字早于密集 `Surface` 自动 GPU 路径，所以其中「曲面 — painter」是旧的逐面路线，不是今天的默认：

| 行 | RTM 默认 | ManimCE 0.21 默认 | CE 默认 ÷ RTM 默认 |
| --- | ---: | ---: | ---: |
| 矢量 | 12 ms/帧 | 16 ms/帧 | **1.33×** |
| 密集矢量 | 47 ms/帧 | 69 ms/帧 | **1.47×** |
| 文字 | 13 ms/帧 | 10 ms/帧 | **0.77×** |
| 静态背景 | 12 ms/帧 | 7 ms/帧 | **0.58×** |
| 图片 | 10 ms/帧 | 90 ms/帧 | **9.0×** |
| 图片 + 蒙版 | 10 ms/帧 | 165 ms/帧 | **16.5×** |
| 曲面 — painter | 1,293 ms/帧 | 1,885 ms/帧 | **1.46×** |
| 曲面 — mesh | 10.2 ms/帧 | — | — |

哪些结论能跨机器，哪些不能：

- **GPU 密集的行，数量级能跨机器。** 图片保持 9–16×，旧 painter 约 1.5×，密集矢量约 1.5×。新的密集 `Surface` 默认行与 M4 的旧 painter 行不可直接比较，因为自动 GPU 批处理是后来才加入的。
- **轻负载行的方向不能跨机器。** 在这台 Mac 上，文字的帧率只有 CE 的 **77%**、静态背景只有 **58%**（13 vs 10、12 vs 7 ms/帧）。两者都被“回读并编码一帧 1080p”的固定成本主导；M4 编码 H.264 足够快，而 Cairo 的 CPU 绘制完全不需要回读，于是反超。
- **绝对值更不能跨机器。** RTM 每一行都比参考笔记本快（矢量 27 → 12 ms/帧），但 CE 在轻负载上提升更多（静态 20 → 7 ms/帧）。

## Windows 参考表（RTM 2.0.12，历史测量，仅 ManimCE）

发布用的基线，保留以便对照：同一套脚本在 Windows 11 笔记本上测得（Intel Core Ultra 7 356H、Arc 核显、
Python 3.12.4，2026-11）。两列都是**默认设置**；比例是 **ManimCE ÷ RTM**，3 次取中位数。表中的曲面行早于今天的自动 GPU 批处理。

| 场景类型 | 负载（1080p60，4 秒） | ManimCE 0.21 | RTM 2.0.12 | CE ÷ RTM |
| --- | --- | ---: | ---: | ---: |
| 矢量图元 | 120 个旋转方块 + 2 行标签 | 10.1 s · 42 ms/帧 | 6.6 s · 27 ms/帧 | **1.5×** |
| 密集矢量 | 800 个旋转圆 | 44.3 s · 184 ms/帧 | 32.7 s · 136 ms/帧 | **1.4×** |
| 文字 | 10 行带 updater 的标签 | 6.9 s · 29 ms/帧 | 5.6 s · 23 ms/帧 | **1.2×** |
| 静态背景 | 1,200 个方块 + 8 行标签，一个转子 | 4.8 s · 20 ms/帧 | 3.4 s · 14 ms/帧 | **1.4×** |
| 图片 | 1600×900 静图，缓慢放大 | 44.9 s · 187 ms/帧 | 3.3 s · 14 ms/帧 | **14×** |
| 图片 + 蒙版 | 图片 + 480×270 alpha 蒙版 | 83.4 s · 347 ms/帧 | 2.6 s · 11 ms/帧 | **32×** |
| 密集曲面 — painter | 9,800 面，60 帧 | 4.5 s/帧 | 3.2 s/帧 | **1.4×** |
| 密集曲面 — mesh | 同样几何，走 `MeshBatch` | 4.5 s/帧 | 2.5 ms/帧 | **~1,800×** |

前六行是完整的 240 帧录制（3 次取中位数）。2026-12-25 Windows 全量三引擎测试已用完整 60 帧片段墙钟时间替换这些曲面参考行。

## 优化前后

下面是产生上表数字的内部优化（来自优化记录，并非今天全部重测）：

| 优化 | 负载 | 之前 | 之后 |
| --- | --- | ---: | ---: |
| **密集 `Surface` 自动 GPU 批处理** | 9,800 面旋转 `Surface`，60 帧 | 75.9 s · 1,266 ms/帧（旧 painter） | **0.64 s · 10.7 ms/帧** 完整片段（3 次中位数） |
| **文字字形三角缓存** | 10 行带 updater 的标签，4 s，AMD Radeon 同 GPU | 2.91 s（慢于 MGL 2.38 s） | **2.24 s**（快于 MGL 默认 2.385 / 最优 2.319 s） |
| 静态层烘焙 | 1,200 个静态图元 + 一个转子 | 每帧 160 ms 重绘 | 每帧一个 quad |
| 图片纹理缓存 | 8 张不可见 1600×900 图片 | 82 ms/帧（其中 67 ms 是图片） | 基线 ~15 ms/帧 |
| `Text` 重复构建 | 50 字符标签，第二次构建 | 36 ms | 18 ms |
| 索引批量构建 | 18,432 quad，视角不变 | 13.4 ms | 0.04 ms（命中缓存） |
| 受光 `MeshMobject` | 9,800 面车削体，旋转 | 3.4–4.2 s/帧 | 38–41 ms/帧 |
| Mesh 烘焙 | 9,800 面 | 0.50 s | 0.137 s |
| 3D 面光照向量化 | 9,800 面旋转 `Surface` | 1.82 秒/帧 | 1.59 秒/帧 |

曲面一行来自 2026-12-25 的测量（完整 60 帧片段），其余来自更早的优化记录。前两行是逐帧成本，会随片长成倍放大；`Text` 和索引批量是一次性构建成本；受光 `MeshMobject` 那一行是逐帧成本；mesh 烘焙只发生一次。

## 测试方法

- **机器**：主表是 16 核 Intel Core Ultra 7 356H + Arc/PTL 核显笔记本上的 Linux/X11（`DISPLAY=:1`，ManimGL 走硬件 OpenGL），Python 3.14.10、ffmpeg 9.0.2、`real-time-manim` 2.0.14（PR #239）、ManimCE 0.21.0、ManimGL 1.7.2。2026-12-25 Windows 表是单独一台远程 Windows 11 机器（AMD Ryzen、Radeon 集显 + RTX 5080）；历史 Windows 2.0.12 和 M4 表保留在下方。
- **脚本**：仓库里的 `scripts/bench/`——表中每一行对应的场景类型、图片和曲面用例，可在别的机器上重跑。ManimGL 用同样的场景写法和本地基准目录里的配置（`mgl_config_default/fast/vf.yml`）驱动：`fast` 候选换用 `libx264rgb` + `pixel_format=rgb32`，`vf` 加 `ffmpeg -preset veryfast`。
- **版本**：主表、2026-12-25 Windows 表和 2026-12-26 Windows 同 GPU 表都是 `real-time-manim` 2.0.14（PR #239 代码）；历史 Windows 参考表是 2.0.12。2026-12-26 那次对每个 RTM 子进程设置 `RTM_VULKAN_DEVICE=integrated`，让 Vulkan 与 ManimGL 的 OpenGL 上下文共用 AMD Radeon 集显。ManimCE 0.21.0（Cairo）和 ManimGL 1.7.2 来自同一份源码树。Linux 的 CE 侧固定 Pillow 11.3.0。
- **负载**：1920×1080 @ 60 fps，240 帧（4.0 秒），单进程；关闭 ManimCE 的缓存（`disable_caching`），RTM 使用正常的进程内缓存。每个引擎使用相同的图形、字体、颜色和 updater，只有渲染器不同。
- **录制**：RTM 用 `fast_record_scene`（隐藏窗口，逐帧读回 → ffmpeg）；ManimCE 用 `Scene.render`（Cairo → PyAV）；ManimGL 用其正常 file writer。都以相同分辨率、帧率编码 H.264（MGL `fast` 候选为 `libx264rgb`）。
- **运行次数**：4 秒行把同一负载的各配置交替背靠背执行，取 2 次中位数；20 秒行跑 1 次。其他任务在跑时，笔记本上较轻的场景波动可达 2–3×，单行数字应视为量级参考。
- **曲面**：三个引擎都用完整 60 帧片段墙钟时间（构建 + 渲染 + 编码写文件，排除模块 import），3 次重复，同一套 harness。RTM 默认密集 `Surface` 0.64 s，`veryfast+crf23` 0.46 s；`MeshBatch` 默认 0.67 s / vf23 0.44 s；legacy painter 75.94 s。CE 是一次完整 `manim -qh` 60 帧（134.09 s）。ManimGL 是 3 次完整 60 帧同几何 `MGLSurf` 渲染：默认 0.832 s、fast 0.789 s、vf 最快 0.721 s。RTM 自动 GPU 批处理保留逐角 3D 光照和亚像素描边（索引化填充 + LINE_LIST 线框一次提交）；透明/渐变面、混合光照、场景里还有其它 3D 普通几何体、或少于 512 面的 `Surface` 回退到原来的精确 painter；需要去掉描边/光照时仍可显式使用 `MeshBatch`。
- **历史表**：XWayland/M4/Windows 三节是早于自动密集 `Surface` 路径的旧 ManimCE 测量；其中的 painter/mesh 行是历史基线，不代表今天的默认路径。

## 边界与注意

- 结果与负载强相关。几何密度、透明度和文字量变化时，趋势不变，但数字会移动。
- 各渲染器的画面不是逐字节一致（抗锯齿、MSAA、文字栅格化不同），所以这是吞吐对比，不是像素对比。自动密集 `Surface` 批处理与 ManimCE 9,800 面样例帧的通道平均绝对差约 2/255；旧 painter 和自动批处理的画面差异更大，因为旧的逐面 Bézier 填充没有按深度正确处理这个场景。
- 笔记本频率和核显带宽会随温度变化；在目标机器上引用数字前应重跑。
- `RTM_JOBS` 只在调优候选中：4 秒行单进程默认获胜（`auto` 先 probe 并只在 ≥480 帧拆分）；20 秒行 `RTM_JOBS=4` 获胜（12.90 s vs 默认 16.25 s）。曲面行使用 default/vf23 编码档对比。
- ManimGL 在 mesh 行的 `*` 数值是同几何 `Surface` 代入值，不是 ManimGL `MeshBatch`；ManimGL 没有对应 API。

> 这些数字背后的缓存层次见 [08 缓存、性能与边界](ZH-08-Caching-and-Limits)。
