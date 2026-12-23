> [English](06-Recording) · **简体中文** · [繁體中文](TW-06-Recording) · [日本語](JA-06-Recording) · [한국어](KO-06-Recording) · [हिन्दी](HI-06-Recording) · [Español](ES-06-Recording) · [Português](PT-06-Recording) · [Français](FR-06-Recording) · [Deutsch](DE-06-Recording) · [Русский](RU-06-Recording)

# 06 录制与并行

## 三条录制路径

| 入口 | 窗口 | 帧来源 | 适用 |
| --- | --- | --- | --- |
| `fast_record_scene` | 隐藏 | 每帧 GPU 读回 → ffmpeg pipe | 最快，批量渲染 |
| `record_scene` | 可见 | 渲染线程抓当前 present 的帧 | 实时观看 / 互动 |
| `FrameServer` + `save_frame` | 隐藏 | 按需 `render_at(t)` + PNG | 单帧、缩略图、分镜 |

三者共用 `sync → paint → tick`，所以画面一致。

## fast_record_scene 的流程

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct() 里创建 MLWindow
  ├─ _AutoRecord 包装 close()
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # 逐帧 evaluate + sync + tick
  │    └─ 每帧 readback → ffmpeg stdin
  └─ close() → _finish_fast_record() → ffmpeg 收尾
```

`fast_record_scene` 的帧数来自 `Timeline.frame_times(fps)`，不是 `round(duration*fps)`；这样每个 play 的边界与单帧播放一致。

`count_only=True` 只构造/计时，不写文件；`segment=(start, end)` 导出 BMP 目录而不是 MP4。

## ffmpeg pipe

- 录制时打开一个 ffmpeg 子进程，像素从 staging buffer 直接写 stdin；
- fast record 在 Windows/Linux 通过共享的零拷贝 readback 环读取 BGRA 像素；macOS 默认使用 VideoToolbox（`RTM_MAC_VT=0` 强制走 x264 pipe），隐藏录制默认跳过 present（`RTM_NO_PRESENT=0` 关闭该行为）；旧的 BGR24/BMP 路径仅作回退；
- 编码参数在 `window/recording.py::fast_pipe_ffmpeg_args`；
- 硬件编码器需显式开启：`encoder=` / `RTM_VIDEO_ENCODER`（`h264_nvenc`、`h264_qsv`、`h264_vaapi`、`h264_videotoolbox`）；可用 `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` 调整；
- `ffmpeg` 必须在 `PATH`，否则会给出明确错误。

`_finish_fast_record` 关闭 stdin 并等待编码器退出；`close()` 的顺序保证编码完成后再销毁 Vulkan。

## FrameServer

```python
fs = FrameServer(MyScene)       # 一次 construct + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # 渲染 + 读回
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # PNG 编码/写盘在线程池
fs.flush()
fs.close()
```

- 默认隐藏窗口；
- `render_at` 是单帧渲染，不依赖上一帧；
- `save_frame_async` 用有界队列 + 线程池，主线程只做 GPU 读回。

## jobs=N 并行

### 规划

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # 只用可 import 的 Scene 类
  ├─ FrameServer(scene) 探测       # 一次 construct，拿 n_frames
  ├─ 检查只开一个窗口
  └─ 返回 {jobs, scene_ref, n_frames}
```

`jobs` 只对隐藏窗口、非 `count_only`、非 `segment` 生效；实例、lambda、函数内定义的类都会退回单进程。

### 分块

`_record_worker.frame_block(n_frames, jobs, index)` 把帧区间切成连续块：前 `n_frames % jobs` 个 worker 多一帧，拼接后正好是完整序列。

每个 worker：

1. 在自己的进程里 import 场景；
2. 创建自己的隐藏 `MLWindow`；
3. `FrameServer(scene)` 再跑一次 `construct()`；
4. 只渲染自己那段帧；
5. 写到 `seg_XXX.mp4`；
6. 父进程用 ffmpeg concat 无损拼接。

### 共享 prepare

每个 worker 仍然要重建 mobject（不可 pickle），但昂贵的纯数据可以只算一次：

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # 可 pickle

    def construct(self):
        data = prepared()                   # 父进程算一次，worker 加载
        grid = shared_prepare("grid-v2", build_grid)
```

- 父进程 `prepare()` 一次，写 pickle；
- worker 通过 `prepared()` 加载；
- `shared_prepare(key, builder, version=...)` 是带跨进程锁的通用磁盘缓存；
- `RTM_PREPARE_DIR` 可指向持久缓存。

### 音频与字幕

worker 会把 `add_sound` 的 cue 和 `play(subcaption=...)` 写到 `.sounds.json` / `.subcaptions.json`；父进程在拼接后统一 mux 音频、生成 SRT。

## 录制约束

- 一个进程只能有一个 `MLWindow`；并行靠多进程，不是多窗口。
- `jobs=N` 的 worker 不执行每个动画的 `finish()` / `clean_up_from_scene()`；依赖这些副作用的场景请用 `jobs=None`。
- fast record 遵循请求的 `width=`/`height=`/`fps=`；默认 1920×1080 @ 60fps。
- `cleanup=True` 只删除本次运行的临时输出，不删 `media/Tex` / `media/texts` 缓存。

## 关键文件

- `real_time_manim/record.py`：`fast_record_scene`、`record_scene`、`_parallel_plan`、`_fast_record_parallel`
- `real_time_manim/_record_worker.py`：单个 worker 的帧块与编码
- `real_time_manim/prepare.py`：`prepared`、`shared_prepare`
- `real_time_manim/window/recording.py`：ffmpeg pipe、`_AutoRecord`
