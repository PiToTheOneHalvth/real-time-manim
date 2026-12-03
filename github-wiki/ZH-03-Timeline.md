> [English](03-Timeline) · **简体中文** · [繁體中文](TW-03-Timeline) · [日本語](JA-03-Timeline) · [한국어](KO-03-Timeline) · [हिन्दी](HI-03-Timeline) · [Español](ES-03-Timeline) · [Português](PT-03-Timeline) · [Français](FR-03-Timeline) · [Deutsch](DE-03-Timeline) · [Русский](RU-03-Timeline)

# 03 时间线与帧寻址

## 为什么需要时间线

传统 Manim 的 `Scene.play` 按墙钟逐帧推进，`Mobject` 原地变化。要跳到第 N 帧，必须从 0 重放——录制、预览、并行都会因此变慢。

RTM 的 `Timeline` 把“一个场景”表示成一条全局时间轴上的动画条目：

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # 直接得到 1.5s 的帧
```

前提是动画的 `interpolate(alpha)` 是 **alpha 的纯函数**：在 `begin()` 时捕获起点/终点副本，之后任意 alpha 都能重算状态。

## 数据结构

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration: 最后一条的 start + run_time
  _prepared: finalize() 后为 True
  _baseline: 场景的 authored 状态快照（staggered schedule 才需要）
  _start_snapshots: 每个动画 begin 时的状态
  _frozen_windows: CE freeze_current_frame 的 [start, end)
```

## finalize()

`finalize()` 只做一次，顺序很关键：

1. **判断是否需要 baseline**：如果条目不是全部从 0 开始（`FrameServer` / `jobs=N` 的全局时间轴），先快照 `scene.mobjects` 的完整状态。
2. **按开始时间升序**逐条 `begin()`；每条之前先把更早的条目 advance 到自己的 start，这样链式动画（A 结束接 B）的 B 看到的是 A 的终点，而不是场景初始状态。
3. 记录每个动画的 start snapshot，供 seek 回退到“未开始”的状态。
4. 解析 `Wait` 的 frozen/stepped 语义，建立 `_frozen_windows`。

baseline 是 #122 的修复点：`begin()` 可能调用 `interpolate(0)` 并写入不属于自己的 mobject；没有 baseline，这些写入会污染所有更早的帧。

## evaluate(t)

`evaluate(t)` 只改场景状态，不绘制：

- **首次 / 向前**：场景已经带着上一帧的状态，只需把已开始的条目按开始时间顺序推进。
- **向后 seek / 首次 staggered**：先恢复 baseline，再把“尚未开始”的条目恢复到它们的 start snapshot（按开始时间倒序，保证最早的那个最后写）。
- **frozen window**：不驱动 updater；画面保持，但 `_last_t` 继续前进，窗口结束后的第一帧补上一帧 dt。
- **updater**：`drive_animation_updaters` 先推进动画自己的副本，再插值 mobject，对齐 CE 的 `Scene.update_to_time`。
- **finish hooks**：`finish_hooks=True` 时，条目结束后只执行一次 `finish()`，之后保持终态，避免 Blink 之类被重新插值回去。

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # 改场景状态
  ├─ sync(scene)          # 把状态排成 native 命令
  ├─ tick()               # 录制命令缓冲、提交、present
  └─ request_readback()   # 可选：在 present 前把这一帧拷到 staging buffer
```

顺序不能反：`sync` 必须先把 `t` 的状态排进队列，`tick` 才会画这一帧。早期顺序反了，`render_at(t)` 后读回的是上一帧。

## frame_times(fps)

`Timeline.frame_times` 按 **每个 play 的局部帧网格** 生成时间列表：

- 同一 `start` 的条目算一组；
- 每组用 CE 的帧数规则（`ce_frame_count`）算帧数；
- frozen wait 按 `int()` 计帧，避免 `round(duration*fps)` 与单帧播放不一致。

这样帧号在 `FramePreview`、`FrameServer`、`record_mp4`、并行 worker 里含义一致。

## FrameServer

```python
fs = FrameServer(MyScene)      # 一次 construct + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # 渲染 + 读回
fs.save_frame(1.5, "f.png")
fs.close()
```

`FrameServer` 默认隐藏窗口；`show_frame(t)` 才显示。`save_frame_async` 把 PNG 编码/写盘放到线程池，主线程只做 GPU 读回。

## 有状态动画

以下情况不是 alpha 的纯函数：

- 累积型动画（`Rotate`、`Rotating`、`SpeedModifier`、`ChangeSpeed` 等）；
- 带自己的 updater 的动画；
- 依赖外部状态的自定义 `interpolate_mobject`（模块级计数器、`Story.state(t)` 等）。

`Timeline.add` 会把它们标记为 `stateful`；`strict=True` 直接拒绝。`FrameServer` 仍可运行，但任意 seek 的语义由动画自己负责。自定义动画应把状态放在 mobject 的副本里，或保证 `interpolate(alpha)` 无副作用。

## 关键文件

- `real_time_manim/timeline.py`：`Timeline`、`finalize`、`evaluate`、`render_at`、`frame_times`
- `real_time_manim/frames.py`：`FrameServer`、`grab`、`save_frame`
- `real_time_manim/window/play.py`：实时 `play` 循环
