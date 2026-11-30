# Scene.play / wait / pause / wait_until 參數

驅動一切動畫的入口。RTM 的場景不走 manim 的渲染器，播放統一寫 `win.play(...)`，等待推薦寫 `win.play(Wait(...))`。

## 參數

### `Scene.play`（RTM 寫法：`win.play(...)`）

```python
Scene.play(*anims, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `*anims` | `Animation` / `.animate` 構建器 | — | 可以是**多個動畫對象**（並行播放，總時長取最大 `run_time`），也可以是 `.animate` 構建器。**不接受**裸方法（`win.play(sq.shift, RIGHT)` 報 `TypeError`），也不接受裸 mobject |
| `subcaption` | `str \| None` | `None` | play 級字幕：RTM 的 `win.play` 內存收集字幕文本，與 `subcaption_duration` 配對；錄製結束經 `export_srt()` 在 mp4 旁自動落盤 `.srt`（演示見[分段字幕與聲音](../../01-場景與相機/場景/04-分段字幕與聲音.md)）。`Scene.add_subcaption` 直調寫入同一個 store、同樣會落進 `.srt`（2026-10-19 複核，`tests/test_wiki_marked_gaps.py`） |
| `subcaption_duration` | `float \| None` | `None` | 每條字幕停留的秒數（配合 `subcaption`；本頁無視頻） |
| `subcaption_offset` | `float` | `0` | 字幕相對動畫開始的偏移秒數（同上） |
| `**kwargs` | `Any` | — | 生效的關鍵字：`run_time=` 覆蓋這條 play 裏**每個**動畫的時長、`rate_func=` 覆蓋速率曲線（逐個 `setattr` 到動畫實例），以及 `path_arc=` / `path_arc_axis=` / `path_arc_centers=` / `path_func=`（2026-10-17 起；manim 的 `apply_*` 會把弧轉角經 `play(...)` 傳播）。其餘關鍵字（如 play 級 `lag_ratio=`）**不支持**：現在會打印明確警告（列出未識別項 + "RTM 不支持該參數"），不再靜默吞掉；錯峯要寫在動畫構造器或 `AnimationGroup` 上 |

> **返回**：無。要點：一次 `play` 的總時長 = `max(anim.run_time)`；可以一次播一個列表/生成器：`win.play(*[FadeIn(m) for m in mobs])`。

### `Wait` / `Scene.wait`

```python
# RTM 的等待動畫（從 real_time_manim.vulkan_bind 導入），與 manim 的 Wait 同參
Wait(run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs)

def wait(self, duration=DEFAULT_WAIT_TIME, stop_condition=None, frozen_frame=None) -> None:
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME`（=1.0） | 等待秒數。**能填**任意正數；推薦寫 `win.play(Wait(1.2))`，`Scene.wait(1.2)` 等價（內部就是播一個 `Wait`） |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | 每幀求值：每幀繪製完成後調用一次，為真就提前結束等待；與 `frozen_frame=True` 互斥，同時給會 `ValueError`。見[播放與等待（場景篇）](../../01-場景與相機/場景/03-播放與等待.md) |
| `frozen_frame` | `bool \| None` | `None` | `True` = 等待期間 updaters 一律不驅動、畫面定格；`False` = 照常逐幀步進；`None`（默認）自動判定——沒有任何 updater 時凍結，否則步進 |

> **返回**：無。

### `Scene.pause` / `Scene.wait_until`

```python
def pause(self, duration=DEFAULT_WAIT_TIME) -> None:
def wait_until(stop_condition, max_time=60) -> None:
```

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `duration`（pause） | `float` | `1.0` | `pause` = `wait(..., frozen_frame=True)`：強制靜幀暫停，期間 updaters 不驅動、畫面定格 |
| `stop_condition`（wait_until） | `Callable[[], bool]` | — | 每幀求值，條件為真立即結束等待（不到 `max_time` 也行）；只在正向播放時生效，隨機訪問抽幀仍按完整時長渲染 |
| `max_time` | `float` | `60` | 等待的時長上限；`stop_condition` 提前為真就不到這個時長 |

> **返回**：無。

#### 樣例：win.play 的並行/覆蓋參數與 Wait 等待

一次 `play` 播多個動畫，play 級 `run_time=1.6` / `rate_func=linear` 會逐個 setattr 到每個動畫；再用列表展開 `win.play(*[FadeIn(m) for m in dots])`。最後 `win.play(Wait(1.2))` 靜止 1.2 秒。

```python
import os
from real_time_manim import (
    BLUE,
    DOWN,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PURPLE,
    RED,
    RIGHT,
    UP,
    YELLOW,
    Circle,
    Dot,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    linear,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401

class Page_02_play與wait參數(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 參數 w / h / hidden
        win.scene = self                          # 參數 win.scene

        title = Text("02-Scene.play / wait 參數（win.play 等價）", font_size=42, color=YELLOW).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # —— 步驟 1：一次 play 多個動畫 + play 級 run_time / rate_func ——
        l1 = Text("win.play(Create(sq), FadeIn(ci, scale=0.5),", font_size=30, color=GREY_B)
        l2 = Text("         run_time=1.6, rate_func=linear)   # 逐個 setattr", font_size=30, color=GREY_B)
        sig1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).to_edge(UP).shift(DOWN * 1.05)
        sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.5).shift(LEFT * 2.4 + DOWN * 2.0)
        ci = Circle(radius=0.68, color=GREEN).set_fill(GREEN, 0.5).shift(RIGHT * 2.4 + DOWN * 2.0)
        win.play(FadeIn(sig1, shift=DOWN), run_time=0.4)
        win.play(
            Create(sq),                          # 參數 *anims 之 Create
            FadeIn(ci, scale=0.5),               # 參數 *anims 之 FadeIn(scale)
            run_time=1.6,                        # 參數 **kwargs: run_time（兩個動畫都被拉到 1.6s）
            rate_func=linear,                    # 參數 **kwargs: rate_func
        )
        win.play(FadeOut(VGroup(sig1, sq, ci)), run_time=0.4)

        # —— 步驟 2：列表展開：win.play(*[FadeIn(m) for m in dots]) ——
        l3 = Text("win.play(*[FadeIn(m, shift=DOWN) for m in dots])",
                  font_size=30, color=GREY_B).to_edge(UP).shift(DOWN * 1.05)
        cols = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        dots = VGroup(*[Dot(radius=0.16, color=c).shift(LEFT * 5 + RIGHT * 2 * i + DOWN * 1.9)
                        for i, c in enumerate(cols)])
        win.play(FadeIn(l3, shift=DOWN), run_time=0.4)
        win.play(*[FadeIn(m, shift=DOWN) for m in dots])          # 參數 *anims（列表/生成器展開）
        win.play(Wait(0.4))
        win.play(FadeOut(VGroup(l3, dots)), run_time=0.4)

        # —— 步驟 3：Wait(duration)：≈ Scene.wait(duration) ——
        l4 = Text("win.play(Wait(1.2))   #  ≡  self.wait(1.2)", font_size=30, color=GREY_B)
        l4.to_edge(UP).shift(DOWN * 1.05)
        tr = Triangle(color=ORANGE).scale(0.8).set_fill(ORANGE, 0.5).shift(DOWN * 1.9)
        txt = Text("靜止 1.2 秒", font_size=30, color=GREY_B).next_to(tr, DOWN, buff=0.45)
        win.play(FadeIn(l4, shift=DOWN), FadeIn(tr), FadeIn(txt), run_time=0.4)
        win.play(Wait(1.2))                                        # 參數 duration=1.2
        win.play(Wait(0.4))

        win.play(FadeOut(VGroup(title, l4, tr, txt)), run_time=0.6)
        win.close()


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(Page_02_play與wait參數,
                      out_path=os.path.join(os.path.dirname(here), "RTM output", "02-play與wait參數.mp4"),
                      fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True)
```

這段代碼在做什麼：三步走——

- ① 一條 `win.play` 同時 `Create(sq)` 和 `FadeIn(ci, scale=0.5)`，並用 play 級 `run_time=1.6, rate_func=linear` 把兩個動畫都拉成 1.6 秒勻速（逐個 setattr 的效果）；
- ② 用列表展開一次性 `FadeIn` 六個彩色圓點（`*anims` 接受生成器/列表）；
- ③ 放一個三角和"靜止 1.2 秒"的説明，用 `win.play(Wait(1.2))` 完整等 1.2 秒，畫面紋絲不動。

<video src="../../../zh_CN/03-动画/通用/assets/RTM output/02-play与wait参数.mp4" controls width="560"></video>

> 提醒：`win.play(...)` 的關鍵字裏，`run_time` / `rate_func` 生效，`path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` 也生效（2026-10-17 起，manim 的 `apply_*` 靠這條把弧轉角傳進來）。其餘關鍵字會打印"RTM 不支持該參數"的明確警告（不再靜默吞掉）——看到警告就檢查是不是誤寫在了 play 級。
>
> `Wait` 用 `real_time_manim.vulkan_bind` 裏的那一個，別導 manim 的 `Wait`。

> **2026-10-16 更新**：
>
> - play 級 `subcaption` 三形參已接線（內存收集 + `export_srt()`，錄製結束在 mp4 旁自動落盤 `.srt`；`Scene.add_subcaption` 直調寫入同一個 store，2026-10-19 複核）；
> - play 級未識別關鍵字現在打印明確警告而非靜默忽略；
> - `Scene.pause`（= `wait(..., frozen_frame=True)`，真靜幀）與 `Scene.wait_until`（條件每幀求值、為真即截斷）均已實裝。

無法演示：

- `subcaption` / `subcaption_duration` / `subcaption_offset` —— play 級三形參已支持（內存收集 + `export_srt`，錄製結束在 mp4 旁自動落盤 `.srt`），本頁不演示，見[分段字幕與聲音](../../01-場景與相機/場景/04-分段字幕與聲音.md)；`Scene.add_subcaption` 直調也寫同一個 store（2026-10-19 複核）；
- `Scene.pause` / `Scene.wait_until` 與 `Wait` 的 `stop_condition` / `frozen_frame` —— 已支持，本頁不演示，見[播放與等待（場景篇）](../../01-場景與相機/場景/03-播放與等待.md)；
- play 級 `lag_ratio` —— 無視頻：RTM 的 `win.play` 覆蓋 `run_time` / `rate_func`（以及 2026-10-17 起的 `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func`）這幾個關鍵字，誤傳會打印"RTM 不支持該參數"警告（不再靜默），錯峯要寫在動畫構造器或 `AnimationGroup` 上。

---

相關：[生命週期與公共參數](01-生命週期與公共參數.md) · [.animate 語法](03-animate語法.md) · [播放與等待（場景篇）](../../01-場景與相機/場景/03-播放與等待.md)
