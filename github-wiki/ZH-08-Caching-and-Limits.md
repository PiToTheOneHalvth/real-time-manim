> [English](08-Caching-and-Limits) · **简体中文** · [繁體中文](TW-08-Caching-and-Limits) · [日本語](JA-08-Caching-and-Limits) · [한국어](KO-08-Caching-and-Limits) · [हिन्दी](HI-08-Caching-and-Limits) · [Español](ES-08-Caching-and-Limits) · [Português](PT-08-Caching-and-Limits) · [Français](FR-08-Caching-and-Limits) · [Deutsch](DE-08-Caching-and-Limits) · [Русский](RU-08-Caching-and-Limits)

# 08 缓存、性能与边界

## 缓存层次

RTM 的性能来自“不要每帧重做同一件事”，缓存分布在几层：

| 缓存 | 位置 | 失效方式 |
| --- | --- | --- |
| 文本/公式编译 | manim `media/Tex`、`media/texts` | 内容变化 / `clear_tex_cache()` |
| ImageMobject 纹理 | `mob._rtm_tex_cache` | `_rtm_tex_rev` / `_rtm_alpha_rev` |
| 批量发送回放 | `_rtm_quad_run` / `_rtm_poly_run` | 几何、视口、颜色变化 |
| Mesh 投影 | `MeshBatch._projected`、`_idx_key`、`_lit_key` | `mark_geometry_dirty()` / 视口变化 |
| 静态层 | `MLWindow._static_layer` | 相机/背景/updater 变化 |
| 3D 面着色 | `mob._rtm_shade_cache` | 几何/颜色/光源变化 |

### 文本与公式

- 安装 `[typst]` extra 后，`MathTex` 走进程内 Typst 后端，无需 LaTeX；
- 编译结果落在 manim 的 media 缓存；
- 并行 worker 使用各自的私有 media 目录，避免 SVG/临时文件互相踩踏；
- `restore_tex_cache` / `save_tex_cache` 可以在机器之间搬运编译缓存。

### 图片

`send_image` 只对真正变化的纹理做重活：

- 全透明图片先看 alpha，完全跳过像素处理；
- 静态图片缓存 opaque RGBA buffer、digest 和 ctypes 拷贝；
- 均匀 alpha 的 `set_opacity` 只改 quad opacity，不重写像素 alpha；
- 逐像素 mask 仍会重新上传（相机帧依赖 revision 计数器）。

### Mesh

- `append_indexed` 的样本只投影唯一顶点一次；
- 视口和几何不变时，投影、gather、index buffer 都会复用；
- `mark_geometry_dirty()` 是手动失效入口。

### 静态层

没有 updater 的根可以烘焙成一张纹理，之后每帧只画一个 image quad。它的代价是“像素冻结”，因此任何 updater（包括写别的对象的 updater）都会禁用烘焙。

## 性能模型

一帧的成本大致分为：

```text
CPU：遍历 paint units → 投影 → 填充 native 命令/顶点
GPU：上传 → mesh → painter → images → post
IO： 读回 → ffmpeg（录制时）
```

几个经验值（1080p）：

- 空的 `FrameServer.render_frame` 是毫秒级；
- 文本/曲线密集场景主要受 CPU 发送器和顶点数影响；
- 大网格的主要成本是 Python 投影 + 顶点上传，不是 draw call；
- bloom/tonemap 是一个全屏拷贝 + 半分辨率 pass，1080p 约 0.4ms GPU；
- `jobs=N` 不是线性加速：读回、编码、内存带宽和进程启动都会摊薄收益。

## 诊断

`RTM_DIAGNOSTICS=1` 每次 play 打一行：

```text
[rtm] play 3: 60f 0.42s | static=on mesh=0v tex_uploads=0 post=off
```

含义：

- `static=on/off`：静态层是否参与；
- `mesh=...v`：本 play 最大 mesh 顶点数，接近 262k/524k 时要注意；
- `tex_uploads`：真实纹理上传次数；
- `post=on/off`：后处理是否启用。

`RTM_AUTO_DEPTH_DEBUG=1` 会打印自动深度路径的根数与顶点数。

## 硬约束

- **输出格式**：默认 1920×1080@60；任何 320–7680 px 的偶数边长（面积 ≤ 33.2 Mpx）和 1–240 的整数帧率都会被接受，测试矩阵之外打印一条 warning，离谱值抛 `OutputFormatError`。
- **一个进程一个窗口**：原生 Vulkan 状态是进程全局的；并行录制靠多进程。
- **透明 mesh 无逐像素排序**：共面半透明仍按提交顺序。
- **有状态动画**：`Rotate`、`SpeedModifier`、带 updater 的动画、依赖外部状态的自定义 `interpolate_mobject` 不能保证任意 seek 的纯函数语义。
- **macOS**：需要 MoltenVK（`brew install molten-vk`）；bloom、lit mesh、painter depth 已在 2.0.14 的 macOS 上验证；dylib 中缺失的可选批处理加速会自动回退到 Python 路径。
- **ffmpeg**：录制必须安装并在 `PATH`。

## 常见瓶颈

| 现象 | 常见原因 | 处理 |
| --- | --- | --- |
| 大量文字很慢 | 每帧重复编译/发送字形 | 用缓存、减少每帧 `Text` 重建 |
| 曲面很慢 | painter 逐面发送 | `MeshBatch.from_surface` / `RTM_AUTO_DEPTH` |
| 录制帧数不对 | 用 `duration*fps` 估算 | 用 `Timeline.frame_times` |
| 并行边界跳动 | H.264 I 帧量化噪声 | 用无损中间格式或比较同关键帧 |
| 画面缺一半 | 顶点数超 `MAX_VERTICES` | 拆场景/减少 bezier 细分 |
| mac 打不开 | 没有 MoltenVK | `brew install molten-vk` |

## 关键文件

- `real_time_manim/render/image.py`：图片纹理缓存
- `real_time_manim/window/core.py`：静态层、mesh 提交
- `real_time_manim/window/play.py`：静态层准备、诊断行
- `real_time_manim/render/util.py`：3D 着色缓存
- `real_time_manim/util.py`：文本缓存工具

> 各场景类型的实测加速比见 [09 场景类型性能基准](ZH-09-Performance)。
