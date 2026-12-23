> [English](08-Caching-and-Limits) · [简体中文](ZH-08-Caching-and-Limits) · **繁體中文** · [日本語](JA-08-Caching-and-Limits) · [한국어](KO-08-Caching-and-Limits) · [हिन्दी](HI-08-Caching-and-Limits) · [Español](ES-08-Caching-and-Limits) · [Português](PT-08-Caching-and-Limits) · [Français](FR-08-Caching-and-Limits) · [Deutsch](DE-08-Caching-and-Limits) · [Русский](RU-08-Caching-and-Limits)

# 08 緩存、性能與邊界

## 緩存層次

RTM 的性能來自「不要每幀重做同一件事」，緩存分佈在幾層：

| 緩存 | 位置 | 失效方式 |
| --- | --- | --- |
| 文本/公式編譯 | manim `media/Tex`、`media/texts` | 內容變化 / `clear_tex_cache()` |
| ImageMobject 紋理 | `mob._rtm_tex_cache` | `_rtm_tex_rev` / `_rtm_alpha_rev` |
| 批量發送回放 | `_rtm_quad_run` / `_rtm_poly_run` | 幾何、視口、顏色變化 |
| Mesh 投影 | `MeshBatch._projected`、`_idx_key`、`_lit_key` | `mark_geometry_dirty()` / 視口變化 |
| 靜態層 | `MLWindow._static_layer` | 相機/背景/updater 變化 |
| 3D 面着色 | `mob._rtm_shade_cache` | 幾何/顏色/光源變化 |

### 文本與公式

- 安裝 `[typst]` extra 後，`MathTex` 走進程內 Typst 後端，無需 LaTeX；
- 編譯結果落在 manim 的 media 緩存；
- 並行 worker 使用各自的私有 media 目錄，避免 SVG/臨時文件互相踩踏；
- `restore_tex_cache` / `save_tex_cache` 可以在機器之間搬運編譯緩存。

### 圖片

`send_image` 只對真正變化的紋理做重活：

- 全透明圖片先看 alpha，完全跳過像素處理；
- 靜態圖片緩存 opaque RGBA buffer、digest 和 ctypes 拷貝；
- 均勻 alpha 的 `set_opacity` 只改 quad opacity，不重寫像素 alpha；
- 逐像素 mask 仍會重新上傳（相機幀依賴 revision 計數器）。

### Mesh

- `append_indexed` 的樣本只投影唯一頂點一次；
- 視口和幾何不變時，投影、gather、index buffer 都會複用；
- `mark_geometry_dirty()` 是手動失效入口。

### 靜態層

沒有 updater 的根可以烘焙成一張紋理，之後每幀只畫一個 image quad。它的代價是「像素凍結」，因此任何 updater（包括寫別的對象的 updater）都會禁用烘焙。

## 性能模型

一幀的成本大致分為：

```text
CPU：遍歷 paint units → 投影 → 填充 native 命令/頂點
GPU：上傳 → mesh → painter → images → post
IO： 讀回 → ffmpeg（錄製時）
```

幾個經驗值（1080p）：

- 空的 `FrameServer.render_frame` 是毫秒級；
- 文本/曲線密集場景主要受 CPU 發送器和頂點數影響；
- 大網格的主要成本是 Python 投影 + 頂點上傳，不是 draw call；
- bloom/tonemap 是一個全屏拷貝 + 半分辨率 pass，1080p 約 0.4ms GPU；
- `jobs=N` 不是線性加速：讀回、編碼、內存帶寬和進程啓動都會攤薄收益。

## 診斷

`RTM_DIAGNOSTICS=1` 每次 play 打一行：

```text
[rtm] play 3: 60f 0.42s | static=on mesh=0v tex_uploads=0 post=off
```

含義：

- `static=on/off`：靜態層是否參與；
- `mesh=...v`：本 play 最大 mesh 頂點數，接近 262k/524k 時要注意；
- `tex_uploads`：真實紋理上傳次數；
- `post=on/off`：後處理是否啓用。

`RTM_AUTO_DEPTH_DEBUG=1` 會打印自動深度路徑的根數與頂點數。

## 硬約束

- **輸出格式**：預設 1920×1080@60；任何 320–7680 px 的偶數邊長（面積 ≤ 33.2 Mpx）與 1–240 的整數幀率都會被接受，測試矩陣之外印出一條 warning，離譜值拋 `OutputFormatError`。
- **一個進程一個窗口**：原生 Vulkan 狀態是進程全局的；並行錄製靠多進程。
- **透明 mesh 無逐像素排序**：共面半透明仍按提交順序。
- **有狀態動畫**：`Rotate`、`SpeedModifier`、帶 updater 的動畫、依賴外部狀態的自定義 `interpolate_mobject` 不能保證任意 seek 的純函數語義。
- **macOS**：需要 MoltenVK（`brew install molten-vk`）；bloom、lit mesh、painter depth 已在 2.0.14 的 macOS 上驗證；dylib 中缺少的可選批次加速會自動回退到 Python 路徑。
- **ffmpeg**：錄製必須安裝並在 `PATH`。

## 常見瓶頸

| 現象 | 常見原因 | 處理 |
| --- | --- | --- |
| 大量文字很慢 | 每幀重複編譯/發送字形 | 用緩存、減少每幀 `Text` 重建 |
| 曲面很慢 | painter 逐面發送 | `MeshBatch.from_surface` / `RTM_AUTO_DEPTH` |
| 錄製幀數不對 | 用 `duration*fps` 估算 | 用 `Timeline.frame_times` |
| 並行邊界跳動 | H.264 I 幀量化噪聲 | 用無損中間格式或比較同關鍵幀 |
| 畫面缺一半 | 頂點數超 `MAX_VERTICES` | 拆場景/減少 bezier 細分 |
| mac 打不開 | 沒有 MoltenVK | `brew install molten-vk` |

## 關鍵文件

- `real_time_manim/render/image.py`：圖片紋理緩存
- `real_time_manim/window/core.py`：靜態層、mesh 提交
- `real_time_manim/window/play.py`：靜態層準備、診斷行
- `real_time_manim/render/util.py`：3D 着色緩存
- `real_time_manim/util.py`：文本緩存工具

> 各場景類型的實測加速比見 [09 場景類型性能基準](TW-09-Performance)。
