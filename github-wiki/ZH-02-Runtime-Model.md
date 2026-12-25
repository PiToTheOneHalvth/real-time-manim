> [English](02-Runtime-Model) · **简体中文** · [繁體中文](TW-02-Runtime-Model) · [日本語](JA-02-Runtime-Model) · [한국어](KO-02-Runtime-Model) · [हिन्दी](HI-02-Runtime-Model) · [Español](ES-02-Runtime-Model) · [Português](PT-02-Runtime-Model) · [Français](FR-02-Runtime-Model) · [Deutsch](DE-02-Runtime-Model) · [Русский](RU-02-Runtime-Model)

# 02 运行模型

## Scene 生命周期

RTM 不驱动 ManimCE 的 `Scene.render()`；录制器在内部调用一个显式的生命周期：

```text
scene.setup()
scene.construct()
scene.tear_down()
```

实现见 `record.scene_lifecycle()`。用户只写 `construct()`，在其中：

1. 创建 `MLWindow`；
2. `win.scene = self` 绑定场景；
3. `self.add(...)` 放静态内容；
4. `win.play(...)` 播放动画 / 等待；
5. `win.close()` 收尾（录制时还会结束编码）。

`MLWindow` 的注册表保证一个进程只允许一个活动窗口；第二个窗口会直接报错，因为原生 Vulkan 状态是进程全局的。

## 窗口初始化

`MLWindow.__init__` 大致做这些事：

- 找到并 `ctypes.CDLL` 加载 `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so`；
- 绑定导出函数（`Vulkan_Init`、`AddRect`、`AddImageQuad`、`AddMesh...`）；
- 调用 `Vulkan_InitEx(w, h, hidden)` 创建 instance/surface/device/swapchain；
- 失败时先 `Vulkan_Shutdown()` 再抛异常，避免留下半初始化状态。

`with MLWindow(...) as win:` 会在退出块时 `close()`；进程退出时还有 `atexit` 兜底，但显式 `close()` 才能完成手动 fast record 并报告编码错误。

## play() 的两个模式

`MLWindow` 有一个类级 `_schedule_mode`：

### 实时模式（默认）

`win.play(*animations, run_time=...)`：

1. 解析动画时长、`Wait` 是否冻结；
2. 为这一组动画构建 `Timeline`；
3. 按帧循环：`timeline.evaluate(t)` → `sync(scene)` → `tick()`；
4. 结束时执行每个动画的 `finish()` / `clean_up_from_scene()`；
5. 推进 `_cursor`。

### 调度模式（`FrameServer` / worker）

`FrameServer` 临时把 `_schedule_mode = True` 再执行 `construct()`：

- `win.play(...)` **不画**，只把动画追加到 `win._sched`；
- `_cursor` 累加，形成全局时间轴；
- `construct()` 结束后 `window.build_timeline()` 一次性 `finalize()`；
- 之后任意 `render_frame(t)` 只做 `evaluate` + 绘制。

这就是“一次 construct，任意帧”的来源。

```text
实时：play → Timeline → 每帧 evaluate + sync + tick
调度：play → _sched（只记录） → build_timeline() → FrameServer.render_frame(t)
```

## 每帧的 sync / tick

`MLWindow.sync(scene)` 是 Python 侧每帧的入口，负责：

- 发布相机（`camera_state`：frame center、height、rotation、focal distance、light source）；
- 发布背景色；
- 判断是否可以使用静态层；
- 收集场景根、计算 paint order；
- 如果有满足条件的密集 `Surface` 根，由 `window/fast_surface.py` 自动构建该帧的 mesh；否则提交显式 mesh / 场景里的 `MeshMobject`；
- 把 painter 图元交给 native 命令列表；仅做平移的纯填充 `Text` 根会通过 `AddPaintTriangles` 提交缓存字形三角形。

`tick()` 触发原生 `Vulkan_Tick`：录制命令缓冲、提交、present（或读回）。

## 相机与 2D/3D

- 2D 场景没有旋转矩阵：投影是仿射的，paint order 退回文档顺序 + `z_index`。
- 3D 场景（`ThreeDCamera` / `set_camera_orientation`）发布旋转矩阵：发送器按相机空间投影，paint order 按相机深度排序。
- `fixed_in_frame_mobjects` 不参与旋转，保持屏幕坐标（字幕、标题）。

## close() 的顺序

`close()` 先停止录制线程 / fast record，再 `Vulkan_Shutdown()`。顺序不能反：录制线程还在读 swapchain 时关闭 Vulkan 会崩。

`record._AutoRecord` 在真正的 `close()` 之前插入 `_finish_fast_record()` / `stop_record()`，所以录制场景里写普通的 `win.close()` 就会完成编码。

## 关键文件

- `real_time_manim/window/core.py`：窗口构造、DLL 绑定、`sync`
- `real_time_manim/window/play.py`：`play` 循环、时间线渲染
- `real_time_manim/window/recording.py`：`close`、录制生命周期
- `real_time_manim/record.py`：`scene_lifecycle`
- `real_time_manim/frames.py`：调度模式与 `FrameServer`
