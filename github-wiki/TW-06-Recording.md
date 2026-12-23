> [English](06-Recording) · [简体中文](ZH-06-Recording) · **繁體中文** · [日本語](JA-06-Recording) · [한국어](KO-06-Recording) · [हिन्दी](HI-06-Recording) · [Español](ES-06-Recording) · [Português](PT-06-Recording) · [Français](FR-06-Recording) · [Deutsch](DE-06-Recording) · [Русский](RU-06-Recording)

# 06 錄製與並行

## 三條錄製路徑

| 入口 | 窗口 | 幀來源 | 適用 |
| --- | --- | --- | --- |
| `fast_record_scene` | 隱藏 | 每幀 GPU 讀回 → ffmpeg pipe | 最快，批量渲染 |
| `record_scene` | 可見 | 渲染線程抓當前 present 的幀 | 實時觀看 / 互動 |
| `FrameServer` + `save_frame` | 隱藏 | 按需 `render_at(t)` + PNG | 單幀、縮略圖、分鏡 |

三者共用 `sync → paint → tick`，所以畫面一致。

## fast_record_scene 的流程

```text
fast_record_scene(SceneCls, out.mp4)
  ├─ scene_lifecycle(scene)        # setup/construct/tear_down
  │    └─ construct() 中創建 MLWindow
  ├─ _AutoRecord 包裝 close()
  ├─ enable_fast_record(out, fps, hidden)
  ├─ _run_timeline(...)            # 逐幀 evaluate + sync + tick
  │    └─ 每幀 readback → ffmpeg stdin
  └─ close() → _finish_fast_record() → ffmpeg 收尾
```

`fast_record_scene` 的幀數來自 `Timeline.frame_times(fps)`，不是 `round(duration*fps)`；這樣每個 play 的邊界與單幀播放一致。

`count_only=True` 只構造/計時，不寫文件；`segment=(start, end)` 導出 BMP 目錄而不是 MP4。

## ffmpeg pipe

- 錄製時打開一個 ffmpeg 子進程，像素從 staging buffer 直接寫 stdin；
- fast record 在 Windows/Linux 透過共享的零拷貝 readback 環讀取 BGRA 像素；macOS 預設使用 VideoToolbox（`RTM_MAC_VT=0` 強制走 x264 pipe），隱藏錄製預設跳過 present（`RTM_NO_PRESENT=0` 關閉此行為）；舊的 BGR24/BMP 路徑僅作回退；
- 編碼參數在 `window/recording.py::fast_pipe_ffmpeg_args`；
- 硬體編碼器需明確開啟：`encoder=` / `RTM_VIDEO_ENCODER`（`h264_nvenc`、`h264_qsv`、`h264_vaapi`、`h264_videotoolbox`）；可用 `crf` / `preset` / `bitrate` / `threads` / `vaapi_device` 調整；
- `ffmpeg` 必須在 `PATH`，否則會給出明確錯誤。

`_finish_fast_record` 關閉 stdin 並等待編碼器退出；`close()` 的順序保證編碼完成後再銷燬 Vulkan。

## FrameServer

```python
fs = FrameServer(MyScene)       # 一次 construct + build_timeline
fs.render_frame(t)              # O(1)
fs.grab(t)                      # 渲染 + 讀回
fs.save_frame(t, "f.png")
fs.save_frame_async(t, "f.png") # PNG 編碼/寫盤在線程池
fs.flush()
fs.close()
```

- 默認隱藏窗口；
- `render_at` 是單幀渲染，不依賴上一幀；
- `save_frame_async` 用有界隊列 + 線程池，主線程只做 GPU 讀回。

## jobs=N 並行

### 規劃

```text
_parallel_plan(scene, jobs)
  ├─ _scene_token()              # 只用可 import 的 Scene 類
  ├─ FrameServer(scene) 探測       # 一次 construct，拿 n_frames
  ├─ 檢查只開一個窗口
  └─ 返回 {jobs, scene_ref, n_frames}
```

`jobs` 只對隱藏窗口、非 `count_only`、非 `segment` 生效；實例、lambda、函數內定義的類都會退回單進程。

### 分塊

`_record_worker.frame_block(n_frames, jobs, index)` 把幀區間切成連續塊：前 `n_frames % jobs` 個 worker 多一幀，拼接後正好是完整序列。

每個 worker：

1. 在自己的進程中 import 場景；
2. 創建自己的隱藏 `MLWindow`；
3. `FrameServer(scene)` 再跑一次 `construct()`；
4. 只渲染自己那段幀；
5. 寫到 `seg_XXX.mp4`；
6. 父進程用 ffmpeg concat 無損拼接。

### 共享 prepare

每個 worker 仍然要重建 mobject（不可 pickle），但昂貴的純數據可以只算一次：

```python
class Film(Scene):
    @classmethod
    def prepare(cls):
        return {"verts": build_terrain()}   # 可 pickle

    def construct(self):
        data = prepared()                   # 父進程算一次，worker 加載
        grid = shared_prepare("grid-v2", build_grid)
```

- 父進程 `prepare()` 一次，寫 pickle；
- worker 通過 `prepared()` 加載；
- `shared_prepare(key, builder, version=...)` 是帶跨進程鎖的通用磁盤緩存；
- `RTM_PREPARE_DIR` 可指向持久緩存。

### 音頻與字幕

worker 會把 `add_sound` 的 cue 和 `play(subcaption=...)` 寫到 `.sounds.json` / `.subcaptions.json`；父進程在拼接後統一 mux 音頻、生成 SRT。

## 錄製約束

- 一個進程只能有一個 `MLWindow`；並行靠多進程，不是多窗口。
- `jobs=N` 的 worker 不執行每個動畫的 `finish()` / `clean_up_from_scene()`；依賴這些副作用的場景請用 `jobs=None`。
- fast record 遵循請求的 `width=`/`height=`/`fps=`；預設 1920×1080 @ 60fps。
- `cleanup=True` 只刪除本次運行的臨時輸出，不刪 `media/Tex` / `media/texts` 緩存。

## 關鍵文件

- `real_time_manim/record.py`：`fast_record_scene`、`record_scene`、`_parallel_plan`、`_fast_record_parallel`
- `real_time_manim/_record_worker.py`：單個 worker 的幀塊與編碼
- `real_time_manim/prepare.py`：`prepared`、`shared_prepare`
- `real_time_manim/window/recording.py`：ffmpeg pipe、`_AutoRecord`
