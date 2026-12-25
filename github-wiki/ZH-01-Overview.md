> [English](01-Overview) · **简体中文** · [繁體中文](TW-01-Overview) · [日本語](JA-01-Overview) · [한국어](KO-01-Overview) · [हिन्दी](HI-01-Overview) · [Español](ES-01-Overview) · [Português](PT-01-Overview) · [Français](FR-01-Overview) · [Deutsch](DE-01-Overview) · [Русский](RU-01-Overview)

# 01 总览与架构

## RTM 是什么

RTM 把 ManimCE 的场景“导演”与 Vulkan 的“光栅化”拆开：

- **ManimCE** 负责 `Mobject`、`Animation`、`Scene`、`Camera`、布局、颜色、文本、图表等数据模型。
- **RTM** 负责时间线、绘制顺序、原生顶点/纹理上传、Vulkan 渲染、读回与录制。

所以 `from real_time_manim import *` 拿到的仍是 ManimCE 的类；RTM 在 import 时安装补丁，并把原生渲染器接进 `MLWindow`。

```text
用户脚本
  └─ Scene / Mobject / Animation   （ManimCE 数据模型）
       └─ MLWindow                  （RTM 窗口 + 原生绑定）
            ├─ sync / paint          （Python 侧：顺序、投影、命令）
            └─ vulkan_core.dll/.dylib/.so（原生侧：Vulkan）
```

## 组件

| 层 | 位置 | 职责 |
| --- | --- | --- |
| 场景与时间线 | `real_time_manim/timeline.py`, `frames.py` | 动画调度、帧寻址、`FrameServer` |
| 窗口与绘制 | `real_time_manim/window/` | `MLWindow`、`sync`、paint queue、录制 |
| 发送器 | `real_time_manim/render/` | 把 shape/text/image/mesh 转成原生命令 |
| 原生层 | `native/` | Vulkan 初始化、管线、顶点构建、读回、后处理 |
| 跨平台平台层 | `native/platform.c`, `native/platform_linux.c`, `native/platform_mac.m` | Win32 / Linux (X11/XCB) / Cocoa + MoltenVK |

## 五种执行方式

| 方式 | 入口 | 特点 |
| --- | --- | --- |
| 实时窗口 | `MLWindow.play(...)` | 按墙钟推进，边画边看 |
| 按帧取图 | `FrameServer.render_frame(t)` | 只 `construct()` 一次，之后 O(1) |
| 离线录制 | `fast_record_scene` | 隐藏窗口，逐帧读回 → ffmpeg |
| 实时录制 | `record_scene` | 可见窗口，渲染线程抓帧 |
| 并行录制 | `jobs=N` | 多进程分段，最后无损拼接 |

`FramePreview` 在同一套帧网格上提供滑块/终端交互式拖帧界面。

## 设计取舍

1. **帧可寻址优先**：一个场景先变成时间线，任意 `t` 都能直接求值，不要求从 0 重放。
2. **单一绘制路径**：实时、截图、录制、并行 worker 都走 `sync → paint → native`，避免“预览和成片不一样”。
3. **一个进程一个窗口**：原生 Vulkan 状态是进程全局的（`g_inst` / `g_dev` / `g_swapchain`），多窗口尚未支持。
4. **显式输出**：尺寸和帧率由 API 决定（`MLWindow(w, h, fps=)` 或录制器的 `width=`/`height=`/`fps=`），默认 1920×1080@60；不在测试矩阵内的合法组合会打印一条 warning。
5. **ManimCE 兼容**：动画的 `finish()`、`clean_up_from_scene()`、updater、`z_index` 等语义尽量按 CE 执行。

## 代码地图

```text
real_time_manim/
  __init__.py          # 命名空间重组、懒加载 RTM 入口
  record.py            # fast_record_scene / record_scene / 并行调度
  frames.py            # FrameServer：一次构造，任意帧
  timeline.py          # Timeline：begin/evaluate/render_at/frame_times
  preview.py           # 交互式预览（slider / terminal）
  window/
    core.py            # DLL 绑定、camera 发布、sync
    paint.py           # 具体 mobject → native Add* 发送器
    paint_order.py     # CE 绘制顺序与 _PaintQueue
    play.py            # play 循环、时间线渲染、静态层
    fast_surface.py    # 密集 Surface GPU 批量 + 快速刚体 Rotate
    recording.py       # 截图、ffmpeg pipe、录制生命周期
  render/              # shape/text/image 发送、shading、缓存
    text/vmobject.py   # 字形发送器 + 缓存纯平移三角形批次
native/
  vulkan_init.c        # instance/device/swapchain/render pass/pipelines
  vulkan_draw.c        # 命令回放、顶点上传、命令缓冲录制
  vulkan_texture.c     # 图片纹理管线与交错绘制
  vulkan_post.c        # bloom/tonemap 后处理
  platform.c/.m/.linux.c        # 平台入口、形状池、读回
  readback_common.c    # Windows/Linux 共享 readback 环
  draw_state.c         # 共享图元队列 + 快速 run 发送
```

> 下一章从 `Scene` 的生命周期和 `MLWindow` 开始。
