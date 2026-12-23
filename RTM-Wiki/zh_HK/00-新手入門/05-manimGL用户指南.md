# ManimGL 用户指南

如果你以前用 **ManimGL**（3b1b 的 `manimgl` 交互式版本）寫過動畫，本頁把它的各個函數在 real-time-manim 裏對應成什麼。RTM 和 manimGL 一樣是**實時渲染引擎**（manimGL 用 OpenGL，RTM 用 Vulkan，快約 1.9–2.8 倍），但互動方式完全不同：RTM **沒有 `manimgl` 命令行、沒有中途 `embed`、沒有改代碼自動重載**，交互換成「幀預覽窗口」。

## 函數對照表

| ManimGL 寫法 | RTM 寫法 | 説明 |
| --- | --- | --- |
| `manimgl scene.py`（彈窗口播動畫） | 腳本直接跑 `construct`，或 `FramePreview(S).run()` | RTM 的窗口由 `MLWindow` 在 `construct` 裏創建 |
| `manimgl scene.py -w`（寫視頻） | `fast_record_scene(S, out_path="out.mp4")` | 離線快速出片，幀級精確 |
| `manimgl scene.py -w -o`（寫完自動打開） | 出片後自己打開 mp4 | 沒有自動打開 |
| `-l / -m / -h` 畫質檔 | 無 | RTM 不分檔位：默認 1920×1080@60，用 `MLWindow(w, h, fps=)` 或 `fast_record_scene(..., width=, height=, fps=)` 直接指定 |
| `self.embed()`（中途掉進 Python REPL） | 無 | 想要「停在某一幀」用 `FramePreview` 跳幀 |
| `self.wait()` 彈出輸入框 | `FramePreview` 的 `p`（播放）/ `s`（存 PNG）/ `q`（退出） | 沒有場景內的輸入框 |
| `self.wait(stop_condition=...)` | `win.play(Wait(..., stop_condition=...))` | 保留；但只在正向播放時生效（跳幀時不安全） |
| 改代碼自動重載（live edit） | 無 | 改完重跑腳本 |
| `%%manim -w` IPython magic | 無 | 在腳本里跑，不用 magic |
| `config.renderer = "opengl"` | 無 | RTM 固定 Vulkan，沒得選 |
| `-s, --skip_animations`（跳到結尾） | `FrameServer.save_frame(fs.duration, path)` | 任意幀 O(1) 直達，含最後一幀 |
| `gui` 面板（pyqt 控件） | 無 | 控制條只有幀預覽那一條（輸入框 / 滑塊） |
| `self.add_sound(...)` | 同名 | 可用；`gain` 單位是 **dB** |
| `from manimlib import *` | `from real_time_manim import *` | RTM 的命名空間是 **ManimCE 0.21.0**，不是 manimGL 的 `manimlib`——類名/動畫名大多相同，個別細節以 CE 為準 |

## 最小場景形狀

manimGL 裏 `construct` 直接寫 `self.play(...)`，RTM 裏多一個窗口對象：

```python
from real_time_manim import *
from real_time_manim.record import fast_record_scene

class MyScene(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口（默認 1920×1080@60；w、h、fps= 選別的）
        win.scene = self   #把場景綁定給窗口（必須）
        circle = Circle(color=YELLOW).set_fill(YELLOW, 0.5)
        win.play(FadeIn(circle), run_time=1.7)   #淡入一個圓，時長1.7秒
        win.play(circle.animate.shift(RIGHT * 3), run_time=1.7)   #圓向右移，時長1.7秒
        win.play(Wait(1.6))   #等待1.6秒
        win.close()   #關閉窗口（必須，否則視頻不落盤）

fast_record_scene(MyScene, "my_scene.mp4")#導出到項目目錄下的 my_scene.mp4
```

和 manimGL 一樣，動畫是 `alpha`（時間）的純函數，所以任意幀都能立刻算出來——只是入口從「改代碼重載 + `embed`」變成了 [幀預覽](03-三種錄製方法.md) 的跳幀。

## 錯誤對照

| 你做了什麼 | 會看到 | 修法 |
| --- | --- | --- |
| 先 `import manimlib` 或 `import manim` 再 `import real_time_manim` | `RuntimeWarning`（類身份來自外部拷貝） | 永遠先導入 `real_time_manim` |
| 用了 `self.embed()` / `interactive_embed` | 屬性不存在 | 用 `FramePreview` 找幀 |
| 忘了 `win.scene = self` | `RuntimeError: win.play() called before the scene was bound...` | 在 `construct` 裏綁定 |
| 忘了 `win.close()` | 輸出文件為空/不完整 | 結尾調 `win.close()` |
| 傳了裸 Mobject 給 `play` | `TypeError: Unexpected argument ... passed to MLWindow.play()` | 用 `FadeIn`/`Create` 包一層，或先 `self.add(...)` |
| 用 manimGL 的 `manimlib` 專用類 | 導入不到或行為不同 | 按 ManimCE 0.21.0 的類名寫（RTM 的命名空間就是它） |

---

相關：[快速開始](02-快速開始.md) ｜ [三種錄製方法](03-三種錄製方法.md) ｜ [ManimCE 用户指南](04-manimCE用户指南.md)
