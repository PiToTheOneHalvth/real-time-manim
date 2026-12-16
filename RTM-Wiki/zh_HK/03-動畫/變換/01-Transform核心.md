# Transform 核心：把 A 變成 B

把一個對象插值變形為另一個對象，有三種核心寫法：

- 整段變形的 `Transform`
- 換人接管的 `ReplacementTransform`
- 「先改目標再動」的 `MoveToTarget`

不手寫 target 的寫法見[用方法 / 函數驅動的變換](02-方法與函數驅動.md)。

## 參數

### Transform

```python
Transform(mobject, target_mobject, path_func=None, path_arc=0, path_arc_axis=None,
          path_arc_centers=None, replace_mobject_with_target_in_scene=False, **kwargs)
```

把 `mobject` 的點集**插值變形**成 `target_mobject`（必要時自動補齊點數/子對象）。播完後 `mobject` 留在場景裏，且已經變成 target 的樣子；`target_mobject` 默認不會被加入場景。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | —（必填） | 被變形的源對象（會被原地改變） |
| `target_mobject` | `Mobject` | —（**必填，無默認**） | 變形目標。RTM 自有 `Transform` **必須顯式傳**（沒有 `=None` 默認）
| `path_func` | `Callable \| None` | `None` | 自定義路徑函數 `(start_pts, end_pts, alpha) -> pts`，見 `manim.utils.paths` |
| `path_arc` | `float` | `0` | 圓弧角度（弧度），`>0` 逆時針 |
| `path_arc_axis` | `np.ndarray \| None` | `None`（→ `OUT`） | 圓弧旋轉軸（3D 時用）；`None` 時內部按 `[0,0,1]` 處理 |
| `path_arc_centers` | `Point3DLike \| None` | `None` | 圓弧中心；給了它且沒給 `path_func` 就自動生成 `path_along_circles` 路徑 |
| `replace_mobject_with_target_in_scene` | `bool` | `False` | `True`：播完把 `mobject` 換成 `target_mobject`（場景裏留下 target） |
| `**kwargs` | … | — | `Animation` 通用參數（`run_time`、`rate_func`…） |

> **返回**：`Transform` 實例（繼承 `Transform(Animation)`）。

### ReplacementTransform

```python
ReplacementTransform(mobject, target_mobject, **kwargs)
```

與 `Transform` 相同的變形，但固定 `replace_mobject_with_target_in_scene=True`：**播完後源對象消失、目標對象接管場景**，做公式推演/概念替換時首選。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | —（必填） | 變形源對象 |
| `target_mobject` | `Mobject` | —（必填） | 變形目標，播完留在場景裏 |
| `**kwargs` | … | — | 全部轉發給 `Transform`（`path_arc`、`path_func`、`path_arc_centers`、`replace_mobject_with_target_in_scene`——顯式傳入會覆蓋默認 `True`——及 `Animation` 通用參數） |

> **返回**：`ReplacementTransform` 實例（繼承 `ReplacementTransform(Transform)`）。

### MoveToTarget

```python
MoveToTarget(mobject, **kwargs)
```

把 `mobject` 變形為 `mobject.target`，也就是 `generate_target` 之後你手工修改的那個副本；`.animate` 語法就是它的語法糖。

**缺 `target` 時兩版都出錯，但錯法不同**：

- ManimCE 版在構造期拋 `ValueError`。
- RTM 自有版的判據是 `hasattr(mobject, "target")`，而 `Mobject` **自帶一個值為 `None` 的 `.target` 屬性**。沒調 `generate_target` 時它取到 `None`，構造不報錯，但 `begin` 時拋 `AttributeError: 'NoneType' object has no attribute 'copy'`。

**先 `generate_target` 再播**，兩版都穩。

| 參數 | 類型 | 默認值 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | —（必填） | 必須先 `generate_target()` 並改好 `mobject.target` |
| `**kwargs` | … | — | 轉發 `Transform` / `Animation` 通用參數 |

> **返回**：`MoveToTarget` 實例（繼承 `MoveToTarget(Transform)`）。

## 樣例

#### 樣例：Transform / ReplacementTransform / MoveToTarget

本頁專屬樣例（`../../../zh_CN/03-动画/变换/assets/RTM code/01-Transform核心.py`）：`Transform` 的 `path_arc` 圓弧路徑與自定義 `path_func`、`ReplacementTransform` 的「源消失目標接管」、`MoveToTarget` 的 `generate_target()` 流程各佔一段。源與目標在形狀 / 位置 / 顏色上都不一樣，方便看清每一步變了什麼。

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    YELLOW,
    DOWN,
    LEFT,
    OUT,
    RIGHT,
    UP,
    PI,
    Circle,
    Scene,
    Square,
    Text,
    Triangle,
    VGroup,
    smooth,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    MoveToTarget,
    ReplacementTransform,
    Transform,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


def arc_up(start_pts, end_pts, alpha):
    """自定義 path_func：(start_pts, end_pts, alpha) -> pts，插值時向上拱一段。"""
    pts = start_pts + (end_pts - start_pts) * alpha
    return pts + np.array([0.0, 1.1 * np.sin(np.pi * alpha), 0.0])


class Page_01_Transform核心(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 參數 w / h / hidden
        win.scene = self                          # 參數 win.scene

        title = Text("Transform 核心 · 把 A 變成 B", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # —— ① Transform：全部文檔參數顯式傳；源與目標形狀 / 位置 / 顏色都不同 ——
        lab1 = VGroup(
            Text("Transform(sq, circ, path_arc=PI / 2,", font_size=30, color=GREY_B),
            Text("  path_func=None, path_arc_axis=OUT,", font_size=30, color=GREY_B),
            Text("  replace_mobject_with_target_in_scene=False)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        circ = Circle(radius=0.8, color=GREEN).set_fill(GREEN, 0.6).move_to(RIGHT * 2.8 + DOWN * 0.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(                                                    # 點集插值變形 + 圓弧路徑
            Transform(sq, circ,                                     # 參數 mobject / target_mobject ✓
                      path_func=None,                               # 參數 path_func=None ✓（下一步換自定義函數）
                      path_arc=PI / 2,                              # 參數 path_arc ✓（非默認 0：走 90° 圓弧）
                      path_arc_axis=OUT,                            # 參數 path_arc_axis ✓（2D 下恆為 z 軸）
                      path_arc_centers=None,                        # 參數 path_arc_centers ✓（見「無法演示」）
                      replace_mobject_with_target_in_scene=False,   # 參數 ✓（默認；播完源留在場景）
                      run_time=2.4),                                # 參數 run_time / **kwargs ✓
            run_time=2.4,
        )
        win.play(FadeOut(VGroup(lab1, sq)), run_time=1.0)

        # —— ② Transform 的 path_func：自定義插值路徑 ——
        lab2 = VGroup(
            Text("Transform(sq2, tri, path_func=arc_up,", font_size=30, color=GREY_B),
            Text("                      run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        tri = Triangle(color=RED).scale(0.8).set_fill(RED, 0.6).move_to(RIGHT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq2), run_time=1.0)
        win.play(                                     # 插值點沿自定義路徑向上拱起再落下
            Transform(sq2, tri, path_func=arc_up, run_time=2.1),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(lab2, sq2)), run_time=1.0)

        # —— ③ ReplacementTransform：播完源消失、目標接管場景 ——
        lab3 = VGroup(
            Text("ReplacementTransform(left, right,", font_size=30, color=GREY_B),
            Text("                     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        left = Text("left", font_size=44, color=BLUE).move_to(LEFT * 3.2 + DOWN * 1.2)
        right = Text("right", font_size=44, color=GREEN).move_to(RIGHT * 3.2 + DOWN * 1.2)
        self.add(left)                              # 源對象先放進場景
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ReplacementTransform(left, right, run_time=2.0), run_time=2.0)
        win.play(FadeOut(VGroup(lab3, right)), run_time=1.0)

        # —— ④ MoveToTarget：先 generate_target() 改好 .target 再播 ——
        lab4 = VGroup(
            Text("sq3.generate_target(); sq3.target.shift(", font_size=30, color=GREY_B),
            Text("  RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)", font_size=30, color=GREY_B),
            Text("MoveToTarget(sq3, run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq3 = Square(side_length=0.9, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.4 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq3), run_time=1.0)
        sq3.generate_target()                       # 參數 mobject.target ✓（先改好目標狀態）
        sq3.target.shift(RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)
        win.play(MoveToTarget(sq3, run_time=2.1), run_time=2.1)

        win.play(FadeOut(VGroup(title, lab4, sq3)), run_time=1.2)
        win.close()                                 # 參數 win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_Transform核心,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Transform核心.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

這段代碼在做什麼：四段演示。

- 第一段把藍色方塊沿 90° 圓弧變形成綠色圓（`path_arc=PI/2`，形狀 / 位置 / 顏色全變，播完方塊以圓的形態留在原位）。
- 第二段換成自定義 `path_func=arc_up`，方塊變三角時每個插值點先向上拱起再落下。
- 第三段 `ReplacementTransform` 把左邊的 `left` 文字變成右邊的 `right`——源直接消失、目標接管。
- 第四段先 `generate_target()` 把目標狀態（右移三格、放大 1.6 倍、填綠）改好，再 `MoveToTarget` 一次播到位。

<video src="../../../zh_CN/03-动画/变换/assets/RTM output/01-Transform核心.mp4" controls width="560"></video>

> 提醒：樣例裏的 `Transform` / `ReplacementTransform` / `MoveToTarget` / `Write` 從 `real_time_manim.vulkan_bind` 導入——RTM 對這組核心變換有自己的實現；`FadeIn` / `FadeOut` / `Create` 以及 `Wait`（RTM 版）同樣從 `vulkan_bind` 導入，普通動畫類從 `real_time_manim` 導入即可。
>
> - `Transform` 播完源對象還在場景裏，只是變成了目標的樣子。
> - 想要「換掉」的效果，要麼顯式 `replace_mobject_with_target_in_scene=True`，要麼直接用 `ReplacementTransform`。

相關：[用方法/函數驅動的變換](02-方法與函數驅動.md)、[位置互換 / 複製式變換](04-位置互換與複製式變換.md)、[淡出—淡入式變換](05-淡出淡入式變換.md)
