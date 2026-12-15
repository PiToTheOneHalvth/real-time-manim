# Fade 家族：FadeIn / FadeOut

最常用的進入與消失動畫：`FadeIn` 從"完全透明 +（可選）偏移/縮放"淡入到正常狀態，`FadeOut` 反向漸隱並自動移出場景；`shift` / `target_position` / `scale` 組合出位移、縮放與透明度的複合效果。

## 參數

### `FadeIn`

```python
FadeIn(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> 源碼裏 `FadeIn.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)`（RTM 自有實現，`real_time_manim/animations/fade_in.py`）。上一行是**實際可用的合併簽名**，兩版一致。

繼承 `FadeIn(Animation)`。三個可選參數各管一頭：

- `shift` 決定方向；
- `target_position` 決定起點位置；
- `scale` 決定起始大小。

`introducer` 在 RTM 側**未固定**（默認 `False`、顯式傳 `True` 生效，無害）。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —（必填） | 一個或多個（多於 1 個時包成 `Group`）。至少傳一個：CE 版拋 `ValueError("At least one mobject must be passed.")`，RTM 自有版 `mobjects` 為空時不報錯、也沒有可動畫對象 |
| `shift` | `np.ndarray \| None` | `None` | 淡入時的位移向量（從 `-shift` 處進入）。**能填** `UP`/`DOWN`/`LEFT`/`RIGHT`/任意向量；`None` 且未給 `target_position` 時為 `ORIGIN`（純透明度變化） |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | 淡入的起點位置。**能填**座標或 mobject（取其**中心**，並自動算出 `shift = target_position - mobject.get_center()`） |
| `scale` | `float` | `1` | 起始縮放倍數：從 `scale` 倍縮放回原大小的同時淡入。**能填**任意正數。2026-10-16 起對**葉子 VMobject**（`Circle`/`Square`/`Dot`）也生效（此前只對有子對象的容器生效、葉子被靜默忽略） |
| `introducer` | `bool` | `False` | RTM 側**未固定**、可傳（默認 `False`）
| 其餘 | — | — | `Animation` 通用參數（`run_time=1.0`、`rate_func=smooth`、`lag_ratio=0`、`name`、`suspend_mobject_updating`、`reverse_rate_function`、`use_override`）。RTM 自有 `FadeIn` **不是 `Transform` 子類**，沒有 `path_arc` / `path_func` 這些形參（傳了會被 `**kwargs` 吞掉、無效） |

> **返回**：`FadeIn` 實例。

#### 樣例：shift / scale / target_position 三種進入方式

方塊 `FadeIn(sq, shift=DOWN, scale=0.5, ...)` 從下方半大處長回原位，圓 `FadeIn(ci, target_position=ORIGIN, ...)` 從畫面中心飄來淡入。

同一行還把 `run_time` / `lag_ratio` / `name` 等 `Animation` 公共參數逐個點名，兩條 `FadeIn` 放進一個 `win.play` 一起播完。

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    smooth, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeInDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-FadeIn", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #写出标题
        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=24, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')",
                  font_size=24, color=GREY_B)
        l3 = Text("FadeIn(c, target_position=ORIGIN)", font_size=24, color=GREY_B)
        lab1 = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #两行 “FadeIn” 签名标签

        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   #演示對象 “sq”
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   #演示對象 “ci”
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)   #標籤從下方淡入
        win.play(
            FadeIn(sq,                               #“*mobjects” 之一
                   shift=DOWN,                       #參數 “shift”：從下方進入
                   scale=0.5,                        #參數 “scale”：從半大長回原大
                   run_time=1.8,                     #參數 “run_time”
                   lag_ratio=0.0,                    #參數 “lag_ratio”
                   name="FadeIn(Square)",            #參數 “name”
                   suspend_mobject_updating=True,    #參數 “suspend_mobject_updating”
                   reverse_rate_function=False,      #參數 “reverse_rate_function”
                   use_override=True),               #參數 “use_override”
            FadeIn(ci,                               #“*mobjects” 之二（另一實例）
                   target_position=ORIGIN,           #參數 “target_position”：從中心飄來
                   run_time=1.8),                    #參數 “run_time”
            run_time=1.8, rate_func=smooth,          #play 級 “rate_func”
        )
        win.play(Wait(1.6))   #進行 1.6s 的等待
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：標籤先把完整調用擺出來，然後兩個對象分別淡入。

- 方塊從下方半大處"長"回原位——`shift` 給方向、`scale` 給起始大小。
- 圓從畫面中心 `ORIGIN` 飄過來淡入——`target_position` 給起點。

括號裏那些 `run_time` / `lag_ratio` / `name` / `suspend_mobject_updating` / `reverse_rate_function` / `use_override` 都是 `Animation` 公共參數，逐條解釋見[生命週期與公共參數](../通用/01-生命週期與公共參數.md)。淡入完成後對象原樣留在場景裏。

<video src="../../../zh_CN/03-动画/淡入淡出/assets/RTM output/01-Fade家族-fadein.mp4" controls width="560"></video>

### `FadeOut`

```python
FadeOut(*mobjects, shift=None, target_position=None, scale=1, **kwargs)
```

> 同 `FadeIn`：RTM 自有 `FadeOut.__init__(self, *mobjects, shift=None, target_position=None, scale=1.0, run_time=1.0, **kwargs)`，三個可選參數由父類 `_Fade` 收下。上一行是**實際可用的合併簽名**，兩版一致。

繼承 `FadeOut(Animation)`。對象**淡出**直至消失，播完自動從場景移除。

`remover=True` 在 RTM 自有版裏是**固定值**：先 `super.__init__` 再覆寫 `self.remover = True`，傳 `remover=False` 也會被蓋掉。

`shift=UP*2` 之類可以做"飄走"效果，`target_position=other` 可以讓對象淡向另一個對象。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | —（必填） | 一個或多個（多於 1 個時包成 `Group`）。至少傳一個：CE 版拋 `ValueError`，RTM 自有版不報錯但也無對象可動畫 |
| `shift` | `np.ndarray \| None` | `None` | 淡出時的位移向量（朝該方向飄出）。**能填**同 `FadeIn`；`None` 且未給 `target_position` 時為 `ORIGIN`（原地漸隱） |
| `target_position` | `np.ndarray \| Mobject \| None` | `None` | 淡出的終點位置。**能填**座標或 mobject（取中心、自動算 `shift`） |
| `scale` | `float` | `1` | 結束縮放倍數：淡出過程中縮到 `scale` 倍。**能填**任意正數。2026-10-16 起對**葉子 VMobject** 也生效（同 `FadeIn`） |
| 其餘 | — | — | 同 `FadeIn`：`Animation` 通用參數（`introducer` 默認 `False` 可傳、`remover` **固定 `True`**）。RTM 自有版另有內部方法 `_park_opacity(mob, value)`（把動畫透明度掛到 paint walk 會訪問的節點上，脱掛包裝的子類才要重寫），非公開參數 |

> **返回**：`FadeOut` 實例。

#### 樣例：shift 飄出 / scale 縮出 / target_position 淡走

上一段留下的方塊、圓先靜態擺進場景，再用兩條 `FadeOut` 分別演示：

- `FadeOut(sq, shift=UP, ...)` 讓方塊朝上飄走；
- `FadeOut(ci, scale=0.3, target_position=ORIGIN, ...)` 讓圓一邊縮到三成大一邊淡向中心。

換行標籤也順手用一條 `FadeOut` 換成新標籤。

```python
from real_time_manim import Scene, Square, Circle, Text, VGroup, \
    BLUE, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, ORIGIN, \
    linear, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class FadeOutDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-FadeOut", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #寫出標題

        l1 = Text("FadeIn(mobject, shift=DOWN, scale=0.5, run_time=1.8,",
                  font_size=30, color=GREY_B)
        l2 = Text("        lag_ratio=0.0, name='FadeIn')   FadeIn(c, target_position=ORIGIN)",
                  font_size=30, color=GREY_B)
        lab1 = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #上一段演示留下的簽名標籤
        sq = Square(side_length=1.3, color=BLUE).next_to(lab1, DOWN, buff=0.6).shift(LEFT * 2.2)   #待淡出的對象 “sq”
        ci = Circle(radius=0.6, color=GREEN).next_to(lab1, DOWN, buff=0.6).shift(RIGHT * 2.2)   #待淡出的對象 “ci”
        self.add(lab1, sq, ci)   #演示對象先靜態進場景（本樣例的主角是 “FadeOut”）
        l3 = Text("FadeOut(sq, shift=UP, run_time=1.7)   FadeOut(ci, scale=0.3, ...)",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   #換行標籤（與 lab1 同槽位）
        win.play(FadeOut(lab1), FadeIn(l3, shift=DOWN), run_time=0.9)   #舊標籤淡出、新標籤就地換上
        win.play(
            FadeOut(sq,                              #“*mobjects” 之一
                    shift=UP,                        #參數 “shift”：朝上飄出
                    run_time=1.7,                    #參數 “run_time”
                    lag_ratio=0.0),                  #參數 “lag_ratio”
            FadeOut(ci,                              #“*mobjects” 之二
                    scale=0.3,                       #參數 “scale”：淡出時縮到 0.3 倍
                    target_position=ORIGIN,          #參數 “target_position”：朝中心淡走
                    run_time=1.7,                    #參數 “run_time”
                    name="FadeOut(Circle)"),         #參數 “name”
            run_time=1.7, rate_func=linear,          #play 級 “rate_func”
        )
        win.play(FadeOut(l3), run_time=0.9)   #標籤也淡出
        win.play(Wait(1.6))   #進行 1.6s 的等待
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：上一段的"結果"用 `self.add` 直接擺進場景（這段的主角是淡出，不用再演一遍進入），開場一條 `FadeOut(lab1)` 把舊標籤換成新標籤。

接着方塊 `shift=UP` 朝上飄走，圓 `scale=0.3` 縮到三成大並 `target_position=ORIGIN` 淡向中心。

`FadeOut` 播完會把對象從場景裏自動移走（`remover=True`），所以最後連標籤也淡出後，畫面乾乾淨淨收尾。

<video src="../../../zh_CN/03-动画/淡入淡出/assets/RTM output/01-Fade家族-fadeout.mp4" controls width="560"></video>

### 手冊「換頁組合」：`AnimationGroup` 一換一

手冊裏的經典換頁寫法：一條 `AnimationGroup(FadeOut(舊, shift=UP), FadeIn(新1, 新2, shift=UP), lag_ratio=0.0)` 讓舊對象朝上換下、新對象同時從下方換上（`AnimationGroup` 自身的參數與更多用法見[AnimationGroup 與錯峯](../組合編排/01-AnimationGroup與錯峯.md)）。

從 `real_time_manim` 頂層導入的 `AnimationGroup` 在 RTM 下正常工作，樣例用的就是它。RTM **自帶版**此前這條組合會"換下照常、換上缺席"，2026-10-16 已修復，兩版均可（見下面提醒）。

#### 樣例：一個換下、一個換上

紅方塊先 `Create` 畫出來，然後 `AnimationGroup(FadeOut(x, shift=UP), FadeIn(ya, yb, shift=UP), lag_ratio=0.0)` 一條把它換成"黃圓 + 綠三角"。

```python
from real_time_manim import Scene, Square, Circle, Triangle, Text, \
    RED, GREEN, YELLOW, GREY_B, UP, DOWN, LEFT, RIGHT, \
    AnimationGroup, Create, FadeIn, FadeOut, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class SwapGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-AnimationGroup swap", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #寫出標題

        l4 = Text("AnimationGroup(FadeOut(x, shift=UP), FadeIn(y1, y2, shift=UP))",
                  font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)   #組合簽名標籤
        x = (Square(side_length=1.2, color=RED).set_fill(RED, 0.6)
             .next_to(l4, DOWN, buff=0.7).shift(LEFT * 2.0))   #要被換下的紅方塊 “x”
        ya = Circle(radius=0.5, color=YELLOW).move_to(x)   #換上對象一：疊在 “x” 原位
        yb = (Triangle(color=GREEN).scale(0.9)
              .next_to(l4, DOWN, buff=0.7).shift(RIGHT * 2.0))   #換上對象二
        win.play(FadeIn(l4, shift=DOWN), run_time=0.9)   #標籤從下方淡入
        win.play(Create(x), run_time=1.3)   #先畫出要被換下的方塊
        win.play(
            AnimationGroup(
                FadeOut(x, shift=UP),                #換下：朝上飄出
                FadeIn(ya, yb, shift=UP),            #換上：新對象從下方淡入
                lag_ratio=0.0,                       #參數 “lag_ratio”：同起同落
            ),
            run_time=2.0,
        )
        win.play(Wait(1.6))   #進行 1.6s 的等待
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：`AnimationGroup` 把"換下"和"換上"塞進同一條 `win.play`，`lag_ratio=0.0` 讓兩半同起同落——視頻裏紅方塊朝上飄走的同時，黃圓綠三角從下方淡入 "x" 的原位，視覺上像舊卡片被新卡片頂替。

<video src="../../../zh_CN/03-动画/淡入淡出/assets/RTM output/01-Fade家族-swap.mp4" controls width="560"></video>

> 提醒：
>
> - `FadeIn`/`FadeOut` 的 `introducer`/`remover` **在 CE 版裏**是構造器固定值，別顯式再傳（直接 `TypeError`）；RTM 自有版 `FadeIn(introducer=...)` 可傳。
> - `FadeTransform` / `FadeTransformPieces` 屬於「變換」章節，不在本頁。

無法演示：

- `introducer`：RTM 自有 `FadeIn` **未固定**、可傳（默認 `False`），CE 版才固定 `True`，傳了就 `TypeError`，兩版畫面無差異；`FadeOut` 的 `remover` 兩邊都固定 `True`，無差異。
- `path_arc` / `path_arc_axis` / `path_arc_centers` / `path_func` / `replace_mobject_with_target_in_scene`：RTM 自有 `FadeIn`/`FadeOut` 不是 `Transform` 子類，沒有這些形參（傳了被吞，純淡入淡出中也看不出來）。
- `*mobjects` 為空：CE 版拋 `ValueError`，RTM 自有版不報錯，均無可視畫面。

---

相關：[生命週期與公共參數](../通用/01-生命週期與公共參數.md) · [Create 與畫線族](../創建與擦除/01-Create與畫線族.md) · [反向擦除](../創建與擦除/02-反向擦除.md)
