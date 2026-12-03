> [English](03-Timeline) · [简体中文](ZH-03-Timeline) · **繁體中文** · [日本語](JA-03-Timeline) · [한국어](KO-03-Timeline) · [हिन्दी](HI-03-Timeline) · [Español](ES-03-Timeline) · [Português](PT-03-Timeline) · [Français](FR-03-Timeline) · [Deutsch](DE-03-Timeline) · [Русский](RU-03-Timeline)

# 03 時間線與幀尋址

## 為什麼需要時間線

傳統 Manim 的 `Scene.play` 按牆鍾逐幀推進，`Mobject` 原地變化。要跳到第 N 幀，必須從 0 重放——錄製、預覽、並行都會因此變慢。

RTM 的 `Timeline` 把「一個場景」表示成一條全局時間軸上的動畫條目：

```python
tl = Timeline(window, scene)
tl.add(FadeIn(sq), start=0.0)
tl.add(Transform(sq, circle), start=1.0)
tl.finalize()
tl.render_at(1.5)      # 直接得到 1.5s 的幀
```

前提是動畫的 `interpolate(alpha)` 是 **alpha 的純函數**：在 `begin()` 時捕獲起點/終點副本，之後任意 alpha 都能重算狀態。

## 數據結構

```text
Timeline
  _entries: [{anim, start, run_time, stateful}, ...]
  duration: 最後一條的 start + run_time
  _prepared: finalize() 後為 True
  _baseline: 場景的 authored 狀態快照（staggered schedule 才需要）
  _start_snapshots: 每個動畫 begin 時的狀態
  _frozen_windows: CE freeze_current_frame 的 [start, end)
```

## finalize()

`finalize()` 只做一次，順序很關鍵：

1. **判斷是否需要 baseline**：如果條目不是全部從 0 開始（`FrameServer` / `jobs=N` 的全局時間軸），先快照 `scene.mobjects` 的完整狀態。
2. **按開始時間升序**逐條 `begin()`；每條之前先把更早的條目 advance 到自己的 start，這樣鏈式動畫（A 結束接 B）的 B 看到的是 A 的終點，而不是場景初始狀態。
3. 記錄每個動畫的 start snapshot，供 seek 回退到「未開始」的狀態。
4. 解析 `Wait` 的 frozen/stepped 語義，建立 `_frozen_windows`。

baseline 是 #122 的修復點：`begin()` 可能調用 `interpolate(0)` 並寫入不屬於自己的 mobject；沒有 baseline，這些寫入會污染所有更早的幀。

## evaluate(t)

`evaluate(t)` 只改場景狀態，不繪製：

- **首次 / 向前**：場景已經帶着上一幀的狀態，只需把已開始的條目按開始時間順序推進。
- **向後 seek / 首次 staggered**：先恢復 baseline，再把「尚未開始」的條目恢復到它們的 start snapshot（按開始時間倒序，保證最早的那個最後寫）。
- **frozen window**：不驅動 updater；畫面保持，但 `_last_t` 繼續前進，窗口結束後的第一幀補上一幀 dt。
- **updater**：`drive_animation_updaters` 先推進動畫自己的副本，再插值 mobject，對齊 CE 的 `Scene.update_to_time`。
- **finish hooks**：`finish_hooks=True` 時，條目結束後只執行一次 `finish()`，之後保持終態，避免 Blink 之類被重新插值回去。

## render_at(t)

```text
render_at(t, readback=False)
  ├─ evaluate(t)          # 改場景狀態
  ├─ sync(scene)          # 把狀態排成 native 命令
  ├─ tick()               # 錄製命令緩衝、提交、present
  └─ request_readback()   # 可選：在 present 前把這一幀拷到 staging buffer
```

順序不能反：`sync` 必須先把 `t` 的狀態排進隊列，`tick` 才會畫這一幀。早期順序反了，`render_at(t)` 後讀回的是上一幀。

## frame_times(fps)

`Timeline.frame_times` 按 **每個 play 的局部幀網格** 生成時間列表：

- 同一 `start` 的條目算一組；
- 每組用 CE 的幀數規則（`ce_frame_count`）算幀數；
- frozen wait 按 `int()` 計幀，避免 `round(duration*fps)` 與單幀播放不一致。

這樣幀號在 `FramePreview`、`FrameServer`、`record_mp4`、並行 worker 中含義一致。

## FrameServer

```python
fs = FrameServer(MyScene)      # 一次 construct + build_timeline
fs.render_frame(1.5)           # O(1)
fs.grab(1.5)                   # 渲染 + 讀回
fs.save_frame(1.5, "f.png")
fs.close()
```

`FrameServer` 默認隱藏窗口；`show_frame(t)` 才顯示。`save_frame_async` 把 PNG 編碼/寫盤放到線程池，主線程只做 GPU 讀回。

## 有狀態動畫

以下情況不是 alpha 的純函數：

- 累積型動畫（`Rotate`、`Rotating`、`SpeedModifier`、`ChangeSpeed` 等）；
- 帶自己的 updater 的動畫；
- 依賴外部狀態的自定義 `interpolate_mobject`（模塊級計數器、`Story.state(t)` 等）。

`Timeline.add` 會把它們標記為 `stateful`；`strict=True` 直接拒絕。`FrameServer` 仍可運行，但任意 seek 的語義由動畫自己負責。自定義動畫應把狀態放在 mobject 的副本里，或保證 `interpolate(alpha)` 無副作用。

## 關鍵文件

- `real_time_manim/timeline.py`：`Timeline`、`finalize`、`evaluate`、`render_at`、`frame_times`
- `real_time_manim/frames.py`：`FrameServer`、`grab`、`save_frame`
- `real_time_manim/window/play.py`：實時 `play` 循環
