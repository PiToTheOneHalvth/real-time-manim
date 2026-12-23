> [English](01-Overview) · [简体中文](ZH-01-Overview) · **繁體中文** · [日本語](JA-01-Overview) · [한국어](KO-01-Overview) · [हिन्दी](HI-01-Overview) · [Español](ES-01-Overview) · [Português](PT-01-Overview) · [Français](FR-01-Overview) · [Deutsch](DE-01-Overview) · [Русский](RU-01-Overview)

# 01 總覽與架構

## RTM 是什麼

RTM 把 ManimCE 的場景「導演」與 Vulkan 的「光柵化」拆開：

- **ManimCE** 負責 `Mobject`、`Animation`、`Scene`、`Camera`、佈局、顏色、文本、圖表等數據模型。
- **RTM** 負責時間線、繪製順序、原生頂點/紋理上傳、Vulkan 渲染、讀回與錄製。

所以 `from real_time_manim import *` 拿到的仍是 ManimCE 的類；RTM 在 import 時安裝補丁，並把原生渲染器接進 `MLWindow`。

```text
用户腳本
  └─ Scene / Mobject / Animation   （ManimCE 數據模型）
       └─ MLWindow                  （RTM 窗口 + 原生綁定）
            ├─ sync / paint          （Python 側：順序、投影、命令）
            └─ vulkan_core.dll/.dylib/.so（原生側：Vulkan）
```

## 組件

| 層 | 位置 | 職責 |
| --- | --- | --- |
| 場景與時間線 | `real_time_manim/timeline.py`, `frames.py` | 動畫調度、幀尋址、`FrameServer` |
| 窗口與繪製 | `real_time_manim/window/` | `MLWindow`、`sync`、paint queue、錄製 |
| 發送器 | `real_time_manim/render/` | 把 shape/text/image/mesh 轉成原生命令 |
| 原生層 | `native/` | Vulkan 初始化、管線、頂點構建、讀回、後處理 |
| 跨平台平台層 | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## 五種執行方式

| 方式 | 入口 | 特點 |
| --- | --- | --- |
| 實時窗口 | `MLWindow.play(...)` | 按牆鍾推進，邊畫邊看 |
| 按幀取圖 | `FrameServer.render_frame(t)` | 只 `construct()` 一次，之後 O(1) |
| 離線錄製 | `fast_record_scene` | 隱藏窗口，逐幀讀回 → ffmpeg |
| 實時錄製 | `record_scene` | 可見窗口，渲染線程抓幀 |
| 並行錄製 | `jobs=N` | 多進程分段，最後無損拼接 |

`FramePreview` 在同一套幀網格上提供滑塊/終端互動式拖幀介面。

## 設計取捨

1. **幀可尋址優先**：一個場景先變成時間線，任意 `t` 都能直接求值，不要求從 0 重放。
2. **單一繪製路徑**：實時、截圖、錄製、並行 worker 都走 `sync → paint → native`，避免「預覽和成片不一樣」。
3. **一個進程一個窗口**：原生 Vulkan 狀態是進程全局的（`g_inst` / `g_dev` / `g_swapchain`），多窗口尚未支持。
4. **顯式輸出**：尺寸與幀率由 API 決定（`MLWindow(w, h, fps=)` 或錄製器的 `width=`/`height=`/`fps=`），預設 1920×1080@60；不在測試矩陣內的合法組合會印出一條 warning。
5. **ManimCE 兼容**：動畫的 `finish()`、`clean_up_from_scene()`、updater、`z_index` 等語義儘量按 CE 執行。

## 代碼地圖

```text
real_time_manim/
  __init__.py          # 命名空間重組、懶加載 RTM 入口
  record.py            # fast_record_scene / record_scene / 並行調度
  frames.py            # FrameServer：一次構造，任意幀
  timeline.py          # Timeline：begin/evaluate/render_at/frame_times
  preview.py           # 交互式預覽（slider / terminal）
  window/
    core.py            # DLL 綁定、camera 發佈、sync
    paint.py           # 具體 mobject → native Add* 發送器
    paint_order.py     # CE 繪製順序與 _PaintQueue
    play.py            # play 循環、時間線渲染、靜態層
    fast_surface.py    # 密集 Surface GPU 批次 + 快速剛體 Rotate
    recording.py       # 截圖、ffmpeg pipe、錄製生命週期
  render/              # shape/text/image 發送、shading、緩存
native/
  vulkan_init.c        # instance/device/swapchain/render pass/pipelines
  vulkan_draw.c        # 命令回放、頂點上傳、命令緩衝錄製
  vulkan_texture.c     # 圖片紋理管線與交錯繪製
  vulkan_post.c        # bloom/tonemap 後處理
  platform.c/.m/.linux.c        # 平台入口、形狀池、讀回
  readback_common.c    # Windows/Linux 共用 readback 環
  draw_state.c         # 共用圖元佇列 + 快速 run 發送
```

> 下一章從 `Scene` 的生命週期和 `MLWindow` 開始。
