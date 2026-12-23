# Real-Time-Manim (RTM)

<p align="center">
  <img src="../banner.jpg" alt="Real-Time-Manim V2 banner" width="880"/>
</p>

<p align="center"><a href="../README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <b>繁體中文</b> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a> · <a href="README.ru.md">Русский</a></p>

一個以 **Vulkan 加速的 [ManimCE](https://www.manim.community/) 即時渲染後端**。RTM 直接驅動
ManimCE 自己的 `Mobject` / `Animation` 資料模型，透過原生 Vulkan 管線渲染，因此同一個場景可以
**即時預覽**、瞬間定位到任意影格，並以比預設渲染器快數倍的速度錄製為 MP4。

**PyPI：** [pypi.org/project/real-time-manim](https://pypi.org/project/real-time-manim/)

> **從這裡開始：** 先看[專案官網](https://team-axioviva.github.io/real-time-manim_website/)
> （概覽、示範和互動式 wiki 圖譜），再看
> [GitHub Wiki](https://github.com/Team-Axioviva/real-time-manim/wiki)（原始碼級講解）。
> 完整繁體中文手冊在 [`RTM-Wiki/zh_HK/`](../RTM-Wiki/zh_HK/README.md)。
>
> **AI agent 請從這裡開始：** 先讀 [`RTM-Wiki/agent/README.md`](../RTM-Wiki/agent/README.md)
> —— 整套 API 已壓縮成一份可 grep 的參考，另有 [`gotchas.md`](../RTM-Wiki/agent/gotchas.md)、
> [`patterns.md`](../RTM-Wiki/agent/patterns.md) 和 [`llms.txt`](../llms.txt)。
> 拍片？[`runbook.md`](../RTM-Wiki/agent/runbook.md) 是經過測試的流程。
> 在全新機器上，[`setup.md`](../RTM-Wiki/agent/setup.md) 給出檢查順序（顯示、GPU、ffmpeg、字型），
> 並用一秒渲染同時驗證這四項。
> 用的是已安裝的套件而非 clone 下來的倉庫？`python -m real_time_manim` 會印出那份索引，
> `--full` 印出合併成單一檔案的整份 wiki，`--path` 印出這些檔案所在目錄；在 Python 中可用
> `real_time_manim.agent_docs()` 與 `real_time_manim.llms()` 存取同一批檔案。

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
[![PyPI](https://img.shields.io/pypi/v/real-time-manim.svg)](https://pypi.org/project/real-time-manim/)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2B%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)
[![PyPI downloads since v2](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FTeam-Axioviva%2Freal-time-manim%2Fmain%2Fassets%2Fv2-downloads.json)](https://pypi.org/project/real-time-manim/)
![GitHub stars](https://img.shields.io/github/stars/Team-Axioviva/real-time-manim.svg)
![Last commit](https://img.shields.io/github/last-commit/Team-Axioviva/real-time-manim.svg)
![Backend: Vulkan](https://img.shields.io/badge/Backend-Vulkan-red.svg)
![ManimCE](https://img.shields.io/badge/ManimCE-0.21.0-yellow.svg)
![AI agents](https://img.shields.io/badge/AI%20agents-llms.txt-blueviolet.svg)
![Website](https://img.shields.io/badge/Website-live-brightgreen.svg)
![Wiki](https://img.shields.io/badge/Wiki-GitHub-blue.svg)

---

## 安裝

```bash
pip install real-time-manim
pip install "real-time-manim[typst]"   # 可選：行程內 Typst 數學排版後端
```

wheel 內含對應平台的原生二進位（Windows 為 `vulkan_core.dll`，Apple Silicon 為
`vulkan_core.dylib`），無需在本機編譯。
需要支援 Vulkan 的 GPU/驅動程式，錄影還需要 `ffmpeg` 在 `PATH` 中。**macOS** 執行時還需要
MoltenVK（`brew install molten-vk`）；Intel Mac 可用 `bash native/build_mac.sh` 自行建置 dylib。

**Linux** 透過 XCB 與 X11 溝通，因此 XWayland 桌面同樣可用。PyPI 上還沒有 Linux 的 wheel；
原始碼發佈包（sdist）已內含預先編譯的 x86-64 `vulkan_core.so`，安裝執行期函式庫後 `pip install`
即可使用。 每個 GitHub Release 也附上 Linux x86-64 wheel。

```bash
sudo apt install libvulkan1 libxcb1 ffmpeg   # 執行期（Debian/Ubuntu）
pip install real-time-manim
python -c "import real_time_manim"            # 快速驗證

# 可選：其他架構或從原始碼 checkout 重新編譯
sudo apt install build-essential libvulkan-dev libxcb1-dev
bash native/build_linux.sh --install          # -> real_time_manim/vulkan_core.so
```

**沒有桌面的機器**（伺服器、容器、純 SSH 連線）沒有可顯示的畫面，會拋出
`RuntimeError: no X11 display ...`。需要無介面匯出畫格時，改用 Xvfb 執行
（`Xvfb :99 & DISPLAY=:99 python scene.py`）。

---

## 快速開始

```python
from real_time_manim import Scene, Square, Create, Wait, BLUE, MLWindow
from real_time_manim.record import fast_record_scene

class Hello(Scene):
    def construct(self):
        win = MLWindow(960, 540)      # 1920x1080@60 是預設值；w、h、fps= 可選別的
        win.scene = self              # 必須綁定
        win.play(Create(Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6)), run_time=1.0)
        win.play(Wait(0.5))
        win.close()                   # 必須呼叫：寫出剩餘資料並完成編碼

fast_record_scene(Hello)              # -> ~/Downloads/output.mp4
```

`MLWindow` 也可以作為上下文管理器：`with MLWindow(...) as win:` 會在退出時自動關閉。

> **不需要另外安裝 ManimCE，也不要 `import manim`。** RTM 內建 ManimCE **0.21.0** 並重新匯出
> 完整命名空間。請先匯入 `real_time_manim`，不要先匯入 `manim`，否則類別同一性會分裂。

---

## 參考影片

標準參考片是一支 38.8 秒、1920×1080 @ 60 fps 的短片：複平面主視覺 → 由輪廓車削出的四元數
3D 切片 → 四維超平面切割 → 片尾卡。它的結構、配色與節奏規則寫在 agent 文件
[`RTM-Wiki/agent/filmcraft.md`](../RTM-Wiki/agent/filmcraft.md) 與
[`RTM-Wiki/agent/runbook.md`](../RTM-Wiki/agent/runbook.md) 中。RTM 是函式庫，不是展示宿主——
套件內的 `real_time_manim/` 不含示範影片。

---

## 亮點

- **即時視窗** —— 預設 1920×1080 @ 60 fps（可設定），程式碼與畫面之間沒有匯出步驟。
- **高速錄製** —— 混合場景下比 ManimCE Cairo 快約 **1.9–2.8×**。每次 play 的靜態根節點會
  烘焙成一張紋理，`Wait` 不需要重繪場景。這個倍率與機器和負載強相關：GPU 密集的場景
  （圖片、mesh）收益大得多，純文字場景在 CPU 很快的機器上可能反而更慢——見
  [效能頁](https://github.com/Team-Axioviva/real-time-manim/wiki/TW-09-Performance)。
  兩個引擎都調到各自最佳設定（CE 的 `max_inflight_encoders`、RTM 的 `jobs`）時，同一批負載在 16 核筆電上可達到 **1.7–7.3×**——見效能頁的 *Best of each* 表。
- **平行影格** —— `jobs="auto"` 會把長場景拆分到多個 worker；`prepare()` /
  `shared_prepare()` 避免每個 worker 重複做昂貴的準備。
- **影格精確跳轉** —— 已準備場景的任意影格都是 O(1)，由 `FrameServer` / `FramePreview` 提供。
- **深度測試 3D** —— `MeshMobject` / `MeshBatch` / `MeshGroup` 使用 GPU 深度緩衝區，相交與
  自遮擋表面會逐像素正確解析。支援 CPU 烘焙的 Manim 著色或原生光照材質。
- **後處理** —— 可選的原生 bloom 與 ACES/Reinhard 色調映射。
- **完整 ManimCE** —— 現有場景無需修改，包括仍寫著 `from manim import ...` 的程式碼。
- **無需 LaTeX 的數學** —— `MathTex` 會路由到行程內 **Typst** 後端（`RTM_TYPST=0` 可關閉）。

**2.0.14 新增：** Linux 支援 —— 原生 X11/XCB 後端、`native/build_linux.sh`、`vulkan_core.so`
的載入邏輯，以及沒有顯示器時明確的 `RuntimeError`。輸出尺寸與影格率現在可以設定（預設
1920×1080 @ 60 fps；超出測試矩陣的值會提出警告），文字/圖像渲染與密集 `Surface` 旋轉加入 GPU
快速路徑，`FramePreview` 改為硬朗直角黑白控制條（slider 或 input 模式，方形控制項、透明底白色
RTM 圖示，並常駐顯示 `SAVE → <out_dir>` 儲存位置）。Windows 與 macOS 維持原有行為。

---

## 3D 與後處理

`MeshMobject` 是真正的 Manim mobject，因此 `shift`、`rotate` 和 `.animate` 會移動網格：

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, MeshMobject, BLUE, UP, DEGREES, MLWindow,
)

class Terrain(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)
        win.scene = self
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)

        surf = Surface(
            lambda u, v: np.array([u, v, 0.35 * np.sin(2 * u) * np.cos(2 * v)]),
            u_range=(-2, 2), v_range=(-2, 2), resolution=(48, 48), fill_color=BLUE,
        ).set_stroke(width=0)

        mesh = MeshMobject.from_surface(surf, shade=True)   # Manim 風格光照
        self.add(mesh)
        win.play(mesh.animate.shift(0.4 * UP), run_time=1.0)
        win.close()
```

- 靜態網格：先 `surf.set_shade_in_3d(False)`，再
  `win.set_mesh(MeshBatch.from_surface(surf))`。它是世界空間快照，不要再 `add` 這個 Surface。
- 原生材質：`MeshMobject.from_surface(surf, lit=True)` 加
  `win.set_mesh_light(ambient=0.25, diffuse=0.9, specular=0.4, shininess=48)`。
  `shade=True` 與 `lit=True` 互斥。
- Bloom/tonemap：`win.set_post(bloom=0.8, threshold=0.75, tonemap="aces")`；
  `set_post(False)` 關閉，`RTM_POST=1` 全域開啟。
- `from_surface()` 只烘焙不透明四邊形；mesh 沒有逐像素透明排序。
  `MeshBatch.MAX_QUADS = 131072`，每幀一個原生網格批次。

---

## 三種產出方式

| 產出 | API | 說明 |
| --- | --- | --- |
| **即時視窗** | `MLWindow` | 直接即時渲染觀看，不寫檔案 |
| **MP4** | `fast_record_scene` / `record_scene` | 隱藏離線（最快）或可見即時；`jobs=N` 平行拆幀 |
| **PNG 影格** | `FrameServer` / `FramePreview` | 任意 `t` 的影格 O(1) 匯出，或互動式拖動預覽 |

```python
from real_time_manim import MLWindow, Square, Create, FrameServer, FramePreview
from real_time_manim.record import fast_record_scene, record_scene

# 1. 即時視窗
win = MLWindow(1920, 1080)
win.scene = MyScene()
win.play(Create(Square()), run_time=1.0)
win.close()

# 2. MP4：隱藏離線（最快）、平行，或可見即時
fast_record_scene(MyScene)
fast_record_scene(MyScene, "out.mp4", jobs=4)
record_scene(MyScene, "live.mp4")

# 3. PNG 影格：單張、時間清單，或互動式拖動
fs = FrameServer(MyScene)
fs.save_frame(2.5, "frame.png")
fs.export_frames("frames/", [0.0, 1.5, 3.0])
fs.close()
FramePreview(MyScene).run()
```

錄製器接受 `Scene` 子類 / 實例 / 無參數 callable，回傳
`{out_path, windows, files, with_audio}`。`jobs="auto"` 只會對可匯入、單視窗、至少 480 幀（60 fps 下 8 秒）的
場景拆分；把昂貴的純資料準備移到 `prepare()`，讓每個 worker 共用。

### 編碼器選項

兩個錄製器接受同一組編碼參數；預設值就是所有已發佈片段錄製時使用的命令（x264 `-crf 18 -preset fast`），
所以不帶參數呼叫與以前逐位元組一致。

| 參數 | 環境變數 | 預設值 | 說明 |
| --- | --- | --- | --- |
| `encoder` | `RTM_VIDEO_ENCODER` | `libx264` | 任意 ffmpeg H.264 編碼器：`h264_vaapi`、`h264_nvenc`、`h264_qsv`、`h264_videotoolbox` |
| `crf` | `RTM_VIDEO_CRF` | `18` | 品質 0–51（x264 CRF / NVENC CQ / VAAPI QP）；硬體編碼時取代位元率 |
| `preset` | `RTM_VIDEO_PRESET` | `fast` | x264 / NVENC 速度預設 |
| `bitrate` | `RTM_VIDEO_BITRATE` | 硬體上 `12M` | 用位元率控制取代品質數值 |
| `threads` | — | 編碼器預設 | 限制編碼器執行緒池 |
| `vaapi_device` | `RTM_VAAPI_DEVICE` | 第一個 `/dev/dri/renderD*` | `*_vaapi` 使用的渲染節點 |

```python
fast_record_scene(MyScene, "gpu.mp4", encoder="h264_vaapi", crf=22)   # Linux 硬體編碼
record_scene(MyScene, "gpu-live.mp4", encoder="h264_nvenc", bitrate="20M")
```

在每幀都在變化的 1080p60 下，Intel Arc 核顯用 `h264_vaapi` 編碼一幀需要 **5.3 ms**，而 x264 在
相近畫質下需要 **14.2 ms**，CPU 佔用少 6 倍。單一場景通常受渲染限制，所以硬體路徑主要換來 CPU
餘裕（以及 `jobs=N` 可用的核心）；預設仍是 x264。VAAPI 需要 Intel 的 iHD 驅動
（`intel-media-driver`）；編碼器不可用時會暴露 ffmpeg 自己的錯誤，而不是靜默回退。

在 **macOS** 上，fast record 預設走 VideoToolbox 而不是 ffmpeg pipe：影格由媒體引擎編碼（無需
1080p 讀回，也無需 pipe），隱藏錄製還會跳過視窗 present（`RTM_NO_PRESENT`）。M4 實測：文字 10 /
靜態 8 ms/幀，CE 同為 10 / 8，且輸出確定。`RTM_MAC_VT=0` 強制走 x264 pipe（上面的選項在那裡生效）；
`RTM_VT_BITRATE`（整數 bit/s，預設 `12000000`，即 12 Mbit/s）設定媒體引擎的目標位元率。沒有
`Vulkan_VTStart` 的建置會自動回退到 pipe。

### GPU 選擇

RTM 優先選擇**獨立 GPU**，並印出實際使用的顯示卡
（`[rtm] Vulkan device 1/2: NVIDIA GeForce RTX 5080 (discrete, 16303 MB) [auto]`），所以混合顯示卡
機器不會再意外用核顯錄製。可用 `MLWindow`、`fast_record_scene`、`record_scene` 或 `FrameServer` 的
`device=`，或環境變數 `RTM_VULKAN_DEVICE` 另選：索引（`0`）、類型（`"discrete"` / `"integrated"`）
或名稱片段（`"5080"`）。匹配不到任何裝置的規則會列出裝置並失敗，而不是靜默換卡。

```python
fast_record_scene(MyScene, "gpu.mp4", device="5080")   # 按名稱
MLWindow(1920, 1080, device=0)                          # 按索引
record_scene(MyScene, "live.mp4", device="discrete")    # 按類型
```

---

## 限制

- 輸出**預設 1920×1080 @ 60 fps**，可設定：`MLWindow(w, h, fps=...)`、`fast_record_scene(..., width=, height=, fps=)`、
  `RTM_RESOLUTION=WxH`、`RTM_FPS=N`。接受任意偶數邊長 320–7680 px（面積 ≤ 33.2 Mpx）與任意整數 1–240 fps；
  矩陣外但合法的組合印出一行提示，離譜值會拋 `OutputFormatError`。非 16:9 時 `config.frame_width` 跟隨像素寬高比（`8 * w / h`）。
- **每個行程只能有一個視窗**；必須設定 `win.scene = self` 並呼叫 `win.close()`
  （`atexit` 只是盡力而為的回退，無法回報編碼器錯誤）。
- 沒有 `manim` CLI——RTM 是函式庫：`MLWindow`、錄製器、`FrameServer`、`FramePreview`、
  `Timeline`。

---

## 聯絡

Bug 與功能請求：[提交 issue](https://github.com/Team-Axioviva/real-time-manim/issues)。
電子郵件：**axioviva@gmail.com**。

---

## 授權

[MIT](../LICENSE)。ManimCE、Vulkan 與 Typst 歸各自專案所有。

---

## Downloads

![PyPI downloads for real-time-manim](../assets/pypi-downloads.svg)

Refreshed weekly, Mondays 00:00 GMT (UTC), from [pypistats.org](https://pypistats.org/packages/real-time-manim).
The chart counts file downloads, not unique users.
