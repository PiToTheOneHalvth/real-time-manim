# AnimationGroup 與錯峯：LaggedStart / LaggedStartMap

手冊「八、組合動畫」前半，講的是把多個動畫當成一個播放的基礎編排工具，以及它的兩個流水式錯峯變體。

`AnimationGroup` 走 RTM 自有實現。`LaggedStart` / `LaggedStartMap` 不在 RTM 自有導出清單裏，用 manim 本體類經 RTM 時間軸渲染；流水錯峯與批量套動畫的效果都實測一致。

## 參數

### AnimationGroup

```python
AnimationGroup(*animations, group=None, run_time=None, rate_func=linear, lag_ratio=0, **kwargs)
```

繼承 `AnimationGroup(Animation)`，來源 `animation/composition.py`。它把多個動畫**當成一個動畫**播放：`run_time=None` 時，總時長自動取"按 `lag_ratio` 排完的時間軸的最大結束時間"；給了 `run_time` 就整體拉伸/壓縮到該時長。`lag_ratio` 決定**下一個動畫在上一個播到多少比例時啓動**（`start[i+1] = start[i] + run_time[i] * lag_ratio`）。

子元素可以是任意動畫或 `.animate` 構建器，還能**嵌套** `AnimationGroup`。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | 子動畫（列表/生成器會被自動展平；每個都會經 `prepare_animation` 轉換）。**能填** 任意動畫與 `.animate` 構建器 |
| `group` | `Group \| None` | `None` | 手動指定整組的容器；默認把所有非 introducer 子動畫的 mobject 收進一個 `Group`。按 CE 語義接收（容器 mobjects 收進組、`get_all_mobjects()` 返回之） |
| `run_time` | `float \| None` | `None` | 總時長；`None` = 按子動畫時間軸自動計算。現已支持構造器傳入：非 `None` 時按 CE 語義整體拉伸/壓縮子動畫時間軸；屬性賦值 `ag.run_time = 1.8` 繼續有效（樣例用的就是它） |
| `rate_func` | `Callable` | `linear` | **組級**速率函數（作用於整條時間軸；子動畫各自還有自己的 `rate_func`）。**能填** `linear`、`smooth`… |
| `lag_ratio` | `float` | `0` | `0` 全部同時開始；`0.5` 下一個在上一個過半時開始；`1` 完全接續 |
| `**kwargs` | `Any` | — | `Animation` 通用參數（`name`、`remover`、`introducer`、`suspend_mobject_updating`…）；`synchronize_with_wall_clock` 不支持且**顯式拒絕**：`True` 拋 `ValueError` |

> **返回**：`Animation`（交給 `play` 播放）。

組合技巧（手冊同節）：

- `run_time=1.5` 傳在 `play` 級別，可統一壓平多個動畫；
- `lag_ratio=0.3` 做"依次啓動"；
- 嵌套組合時，外層管大節奏、內層管小動作；
- 外層 `lag_ratio=1`，即"前一組完全播完再播後一個"。

#### 樣例：三個 .animate 依次啓動，整軸拉伸到 1.8 秒

紅方塊、藍圓、綠三角各配一個 `.animate.shift` 塞進 `AnimationGroup`，`lag_ratio=0.5` 讓三個動作依次啓動；`ag.run_time = 1.8` 屬性賦值把整條時間軸拉伸到 1.8 秒。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class AnimationGroupDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-AnimationGroup", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #寫出標題

        l1 = Text("AnimationGroup(sq.animate.shift(UP),", font_size=30, color=GREY_B)
        l2 = Text("              ci.animate.shift(DOWN), tr.animate.shift(UP),", font_size=28, color=GREY_B)
        l3 = Text("              lag_ratio=0.5, rate_func=linear);  ag.run_time = 1.8", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #簽名標籤
        sq = Square(side_length=1.2, color=RED).set_fill(RED, 0.5).shift(LEFT * 3.4 + DOWN * 1.6)   #紅色方塊（起始高度上移，全程留在畫幅內）
        ci = Circle(radius=0.65, color=BLUE).set_fill(BLUE, 0.5).shift(DOWN * 1.6)   #藍色圓（向下 1.4 後底邊 -3.65 > -4）
        tr = Triangle(color=GREEN).scale(0.8).set_fill(GREEN, 0.5).shift(RIGHT * 3.4 + DOWN * 1.6)   #綠色三角
        win.play(FadeIn(sig), FadeIn(VGroup(sq, ci, tr)), run_time=0.9)   #標籤原地淡入（不壓標題），圖形同步淡入
        ag = AnimationGroup(                                      #參數 “*animations”（3 個 .animate 構建器）
            sq.animate.shift(UP * 1.4),
            ci.animate.shift(DOWN * 1.4),
            tr.animate.shift(UP * 1.4),
            lag_ratio=0.5,                                        #參數 “lag_ratio”（紅→藍→綠依次啓動）
            rate_func=linear,                                     #參數 “rate_func”（組級）
        )
        ag.run_time = 1.8                                         #參數 “run_time”（屬性賦值整體拉伸到 2.9s）
        win.play(ag)   #三個動作依次啓動
        win.play(Wait(1.6))   #停留看結果
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：紅方塊先動，藍圓要等紅方塊播過一半才起步，綠三角再等一輪——`lag_ratio=0.5` 就是"下一個在上一個播到 50% 時啓動"。

三個動作收進一次 `play` 後，`ag.run_time = 1.8` 屬性賦值把整條時間軸拉伸到 1.8 秒。

<video src="../../../zh_CN/03-动画/组合编排/assets/RTM output/01-AnimationGroup与错峰-animationgroup.mp4" controls width="560"></video>

> 提醒：`lag_ratio` 是"**上一個播到多少比例**時啓動下一個"，不是間隔幾秒。
>
> - `0.5` = 過半
> - `1` = 完全接續
> - `0` = 全部同時
>
> `run_time` 構造器傳入與屬性賦值 `ag.run_time = 1.8` 均可。
>
> 樣例裏三個圖形起始高度為 `DOWN * 1.6`，藍圓下移 `1.4` 後中心在 `-3.0`、底邊 `-3.65`（畫幅下界 `-4`），全程留在畫面內；説明標籤也原地淡入，不壓標題。

### LaggedStart

```python
LaggedStart(*animations, lag_ratio=0.05, **kwargs)
```

繼承 `LaggedStart(AnimationGroup)`，來源 `animation/composition.py`。它是 `AnimationGroup` 的便捷版：`lag_ratio` 默認 **0.05**，即"上一個播了 5% 就啓動下一個"，用來製造**流水式錯峯**效果。語義與 `AnimationGroup` 完全一致，只是默認錯峯而不是同時。

樣例用 manim 本體的 `LaggedStart` 經 RTM 時間軸渲染，實測錯峯效果正常。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `*animations` | `Animation \| Iterable[Animation]` | — | 子動畫，同 `AnimationGroup`。**能填** 如 `*[FadeIn(d, shift=DOWN) for d in dots]` |
| `lag_ratio` | `float` | `0.05` | 錯峯比例（與 `AnimationGroup` 的 `0` 不同）。**能填** 0~1 |
| `**kwargs` | `Any` | — | 同 `AnimationGroup`：`group`、`run_time=None`、`rate_func=linear` 與 `Animation` 通用參數 |

> **返回**：`Animation`（交給 `play` 播放）。

#### 樣例：5 個彩點流水式錯峯淡入

5 個不同顏色的 `FadeIn` 交給 `LaggedStart`，錯峯比例放大到 0.3，彩點像流水一樣逐個淡入。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-LaggedStart", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #寫出標題

        l1 = Text("LaggedStart(*[FadeIn(d, shift=DOWN) for d in dots],", font_size=30, color=GREY_B)
        l2 = Text("            lag_ratio=0.3, run_time=2.5)", font_size=30, color=GREY_B)
        sig = VGroup(l1, l2).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #簽名標籤
        cols = [RED, YELLOW, GREEN, BLUE, PURPLE]   #5 個軌道的顏色
        dots = VGroup(*[Dot(radius=0.18, color=c).shift(LEFT * 4.4 + RIGHT * 2.2 * i + DOWN * 1.8)   #5 個彩色點
                        for i, c in enumerate(cols)])
        win.play(FadeIn(sig, shift=DOWN), run_time=0.9)   #標籤淡入
        win.play(LaggedStart(                                    #參數 “*animations”（5 個不同顏色的 FadeIn）
            *[FadeIn(d, shift=DOWN) for d in dots],
            lag_ratio=0.3,                                       #參數 “lag_ratio”（流水式錯峯）
            run_time=2.5,                                        #參數 “run_time”
        ))
        win.play(Wait(1.6))   #停留看結果
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：與 `AnimationGroup` 的區別只在默認值——`LaggedStart` 把 `lag_ratio` 默認設成 0.05，這裏放大到 0.3。5 個彩點像流水一樣一個接一個淡入，`run_time=1.6` 控住整組總時長。

<video src="../../../zh_CN/03-动画/组合编排/assets/RTM output/01-AnimationGroup与错峰-laggedstart.mp4" controls width="560"></video>

> 提醒：`LaggedStart` / `LaggedStartMap` 不在 RTM 自有 39 類的導出清單裏。樣例（見代碼塊）直接 `from real_time_manim import LaggedStart` 就行，拿到的是**內置 ManimCE 版**（頂層 = `from manim import *`，所以 `from manim import LaggedStart` 是同一個類）。時間軸照常驅動，效果與 CE 逐幀一致。

### LaggedStartMap

```python
LaggedStartMap(animation_class, mobject, arg_creator=None, run_time=3.2, lag_ratio=0.05, **kwargs)
```

繼承 `LaggedStartMap(LaggedStart)`，來源 `animation/composition.py`。對 `mobject` 的**每個子對象**生成一個 `animation_class` 並錯峯播放——"按類批量套動畫"的最短寫法。`arg_creator(submob)` 把子對象轉成該動畫的參數列表；不給時默認傳子對象本身。

樣例同樣走 manim 本體類實測出片。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `animation_class` | `type[Animation]` | — | 要批量實例化的動畫類。**能填** `FadeIn`、`ApplyMethod`… |
| `mobject` | `Mobject` | — | 被遍歷的容器，逐個**子對象**處理 |
| `arg_creator` | `Callable \| None` | `None` | `submob -> (動畫參數元組)`；`None` 時直接把 `submob` 作為唯一參數。**能填** 如 `lambda m: (m.set_color, YELLOW)` |
| `run_time` | `float` | `2` | 組總時長 |
| `lag_ratio` | `float` | `0.05` | 錯峯比例（若在 `**kwargs` 裏再傳會被剔除，以本參數為準） |
| `**kwargs` | `Any` | — | 傳給**每個** `animation_class` 實例的參數（如 `rate_func=there_and_back`） |

> **返回**：`Animation`（交給 `play` 播放）。

#### 樣例：arg_creator 讓每個字母逐個染黃再回色

`arg_creator` 把 "manim" 的每個字母轉成 `ApplyMethod(set_color)`，逐字染黃、再由 `there_and_back` 各自回色。

```python
from real_time_manim import (
    Scene, Text, VGroup, Square, Circle, Triangle, Dot,
    RED, BLUE, GREEN, PURPLE, GREY_B, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    ApplyMethod, FadeIn, LaggedStart, LaggedStartMap, Write,
    linear, there_and_back,
)
from real_time_manim.vulkan_bind import MLWindow, AnimationGroup, Wait

class LaggedStartMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #創建一個 RTM 窗口
        win.scene = self   #將名為 “self” 的 manim 窗口，綁定給名為 “win” 的 RTM 窗口
        title = Text("01-LaggedStartMap", font_size=34, color=YELLOW).to_edge(UP)   #頁面標題
        win.play(Write(title), run_time=1.0)   #寫出標題

        l1 = Text("LaggedStartMap(ApplyMethod, words,", font_size=30, color=GREY_B)
        l2 = Text("   lambda m: (m.set_color, YELLOW),", font_size=30, color=GREY_B)
        l3 = Text("   lag_ratio=0.15, run_time=3.2, rate_func=there_and_back)", font_size=28, color=GREY_B)
        sig = VGroup(l1, l2, l3).arrange(DOWN, buff=0.06).next_to(title, DOWN, buff=0.4)   #簽名標籤
        words = Text("manim", font_size=64, color=GREY_B).shift(DOWN * 1.9)   #被逐字染色的詞
        win.play(FadeIn(sig, shift=DOWN), FadeIn(words), run_time=0.9)   #標籤與詞淡入
        win.play(LaggedStartMap(                                 #參數 “animation_class / mobject / arg_creator”
            ApplyMethod, words,
            lambda m: (m.set_color, YELLOW),                     #參數 “arg_creator”（submob -> 參數元組）
            lag_ratio=0.15,                                      #參數 “lag_ratio”
            run_time=3.2,                                        #參數 “run_time”
            rate_func=there_and_back,                            #參數 “**kwargs”（透傳給每個子動畫）
        ))
        win.play(Wait(1.6))   #停留看結果
        win.close()   #關閉 RTM 窗口
```

這段代碼在做什麼：不用手寫 5 個 `ApplyMethod`——`LaggedStartMap` 遍歷 "manim" 的每個字母，`arg_creator` 負責把子對象轉成動畫參數（這裏就是染黃）。`there_and_back` 通過 `**kwargs` 傳給每個子動畫，字母染黃後又各自彈回原色。

<video src="../../../zh_CN/03-动画/组合编排/assets/RTM output/01-AnimationGroup与错峰-laggedstartmap.mp4" controls width="560"></video>

> 提醒：`LaggedStartMap` 的 `**kwargs` 是傳給**每個子動畫**的（如這裏的 `rate_func=there_and_back`），不是組級參數；`arg_creator` 不給時默認把子對象本身當唯一參數。

---

相關：[Succession 順序播放](02-Succession順序播放.md) · [特殊出場](../移動與旋轉/03-特殊出場.md) · [play 與 wait 參數](../通用/02-play與wait參數.md)
