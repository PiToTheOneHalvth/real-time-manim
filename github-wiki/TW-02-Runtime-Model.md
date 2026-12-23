> [English](02-Runtime-Model) · [简体中文](ZH-02-Runtime-Model) · **繁體中文** · [日本語](JA-02-Runtime-Model) · [한국어](KO-02-Runtime-Model) · [हिन्दी](HI-02-Runtime-Model) · [Español](ES-02-Runtime-Model) · [Português](PT-02-Runtime-Model) · [Français](FR-02-Runtime-Model) · [Deutsch](DE-02-Runtime-Model) · [Русский](RU-02-Runtime-Model)

# 02 運行模型

## Scene 生命週期

RTM 不驅動 ManimCE 的 `Scene.render()`；錄製器在內部調用一個顯式的生命週期：

```text
scene.setup()
scene.construct()
scene.tear_down()
```

實現見 `record.scene_lifecycle()`。用户只寫 `construct()`，在其中：

1. 創建 `MLWindow`；
2. `win.scene = self` 綁定場景；
3. `self.add(...)` 放靜態內容；
4. `win.play(...)` 播放動畫 / 等待；
5. `win.close()` 收尾（錄製時還會結束編碼）。

`MLWindow` 的註冊表保證一個進程只允許一個活動窗口；第二個窗口會直接報錯，因為原生 Vulkan 狀態是進程全局的。

## 窗口初始化

`MLWindow.__init__` 大致做這些事：

- 找到並 `ctypes.CDLL` 加載 `vulkan_core.dll` / `vulkan_core.dylib` / `vulkan_core.so`；
- 綁定導出函數（`Vulkan_Init`、`AddRect`、`AddImageQuad`、`AddMesh...`）；
- 調用 `Vulkan_InitEx(w, h, hidden)` 創建 instance/surface/device/swapchain；
- 失敗時先 `Vulkan_Shutdown()` 再拋異常，避免留下半初始化狀態。

`with MLWindow(...) as win:` 會在退出塊時 `close()`；進程退出時還有 `atexit` 兜底，但顯式 `close()` 才能完成手動 fast record 並報告編碼錯誤。

## play() 的兩個模式

`MLWindow` 有一個類級 `_schedule_mode`：

### 實時模式（默認）

`win.play(*animations, run_time=...)`：

1. 解析動畫時長、`Wait` 是否凍結；
2. 為這一組動畫構建 `Timeline`；
3. 按幀循環：`timeline.evaluate(t)` → `sync(scene)` → `tick()`；
4. 結束時執行每個動畫的 `finish()` / `clean_up_from_scene()`；
5. 推進 `_cursor`。

### 調度模式（`FrameServer` / worker）

`FrameServer` 臨時把 `_schedule_mode = True` 再執行 `construct()`：

- `win.play(...)` **不畫**，只把動畫追加到 `win._sched`；
- `_cursor` 累加，形成全局時間軸；
- `construct()` 結束後 `window.build_timeline()` 一次性 `finalize()`；
- 之後任意 `render_frame(t)` 只做 `evaluate` + 繪製。

這就是「一次 construct，任意幀」的來源。

```text
實時：play → Timeline → 每幀 evaluate + sync + tick
調度：play → _sched（只記錄） → build_timeline() → FrameServer.render_frame(t)
```

## 每幀的 sync / tick

`MLWindow.sync(scene)` 是 Python 側每幀的入口，負責：

- 發佈相機（`camera_state`：frame center、height、rotation、focal distance、light source）；
- 發佈背景色；
- 判斷是否可以使用靜態層；
- 收集場景根、計算 paint order；
- 提交顯式 mesh / 場景中的 `MeshMobject`；
- 把 painter 圖元交給 native 命令列表。

`tick()` 觸發原生 `Vulkan_Tick`：錄製命令緩衝、提交、present（或讀回）。

## 相機與 2D/3D

- 2D 場景沒有旋轉矩陣：投影是仿射的，paint order 退回文檔順序 + `z_index`。
- 3D 場景（`ThreeDCamera` / `set_camera_orientation`）發佈旋轉矩陣：發送器按相機空間投影，paint order 按相機深度排序。
- `fixed_in_frame_mobjects` 不參與旋轉，保持屏幕座標（字幕、標題）。

## close() 的順序

`close()` 先停止錄製線程 / fast record，再 `Vulkan_Shutdown()`。順序不能反：錄製線程還在讀 swapchain 時關閉 Vulkan 會崩。

`record._AutoRecord` 在真正的 `close()` 之前插入 `_finish_fast_record()` / `stop_record()`，所以錄製場景中寫普通的 `win.close()` 就會完成編碼。

## 關鍵文件

- `real_time_manim/window/core.py`：窗口構造、DLL 綁定、`sync`
- `real_time_manim/window/play.py`：`play` 循環、時間線渲染
- `real_time_manim/window/recording.py`：`close`、錄製生命週期
- `real_time_manim/record.py`：`scene_lifecycle`
- `real_time_manim/frames.py`：調度模式與 `FrameServer`
