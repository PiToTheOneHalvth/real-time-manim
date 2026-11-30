# スワップ / コピートランスフォーム

このページでは、次の 3 種類のトランスフォームを扱います。

- 「コピー」トランスフォーム。元のオブジェクトをそのまま残します（`TransformFromCopy`）
- `ClockwiseTransform` / `CounterclockwiseTransform`。2 つのオブジェクトを弧に沿って入れ替えます
- `CyclicReplace` / `Swap`。複数のオブジェクトを互いのスロットへ回転移動させます

## 引数

### TransformFromCopy

```python
TransformFromCopy(mobject, target_mobject, **kwargs)
```

**元のオブジェクトは動かさず**、`target_mobject` をまず元のオブジェクトの形に合わせ、その後、自身の形と位置へ補間して戻します。見た目には「元のオブジェクトからコピーが湧き出る」ように見えます。シーン内にないターゲットオブジェクトは自動的に追加されます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | —（必須） | 元のオブジェクト。**変更されません** |
| `target_mobject` | `Mobject` | —（必須） | ターゲットオブジェクト。シーンに追加され、変形します |
| `**kwargs` | … | — | 共通の `Transform` / `Animation` 引数 |

> **戻り値**: `TransformFromCopy` インスタンス（`TransformFromCopy(Transform)` のサブクラス）。

### ClockwiseTransform / CounterclockwiseTransform

```python
ClockwiseTransform(mobject, target_mobject, path_arc=-np.pi, **kwargs)
CounterclockwiseTransform(mobject, target_mobject, path_arc=np.pi, **kwargs)
```

ポイントを**時計回り / 反時計回りの半弧**（既定の弧角度は `-π` / `+π`）に沿ってターゲット位置へ移動させるため、2 つのオブジェクトが直線で交差する代わりに「弧を描いて入れ替わる」ように見えます。どちらもまったく同じ引数を取ります。異なるのは `path_arc` の既定値だけです。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | —（必須） | 元のオブジェクト |
| `target_mobject` | `Mobject` | —（必須） | ターゲットオブジェクト |
| `path_arc` | `float` | Clockwise `-np.pi` / Counterclockwise `+np.pi` | 弧角度。変更可能 |
| `**kwargs` | … | — | `Transform`（`path_func`、`path_arc_axis`、`path_arc_centers`、`replace_mobject_with_target_in_scene`）および共通の `Animation` 引数 |

> **戻り値**: 対応するクラスのインスタンス（どちらも `Transform` サブクラス）。

### CyclicReplace / Swap

```python
CyclicReplace(*mobjects, path_arc=90 * DEGREES, **kwargs)
Swap(*mobjects, path_arc=90 * DEGREES, **kwargs)
```

複数のオブジェクトを**互いのスロットへ回転移動**させます。最初のオブジェクトは 2 番目の位置へ、2 番目は 3 番目へ……最後は最初の位置へ移動します。既定では 90° の弧を描きます。オブジェクトが 2 つの場合は、単純に「スワップ」になります。`Swap` には独自のコンストラクタはありません。実体は同じもので、より分かりやすい名前になっているだけです。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Group` / `VGroup` または複数の `Mobject` | —（必須） | 単一の `Group` が渡された場合はそれをそのまま使用し、それ以外の場合は内部で `Group(*mobjects)` を構築します |
| `path_arc` | `float` | `90 * DEGREES` | 回転が沿う弧角度 |
| `**kwargs` | … | — | 共通の `Transform` / `Animation` 引数 |

> **戻り値**: 対応するクラスのインスタンス（`CyclicReplace(Transform)`、`Swap(CyclicReplace)`）。

## 例

#### サンプル: TransformFromCopy / ClockwiseTransform / CounterclockwiseTransform / CyclicReplace / Swap

ページ固有サンプル（`../../../en_US/03-Animations/Transforms/assets/RTM code/04-Swapping-and-Copy-Transforms.py`）:

- `Swap` は、既定でない `path_arc=180 * DEGREES` を使って 2 つの文字を入れ替えます。
- `TransformFromCopy` は、MathTex の数式を使って元のオブジェクトがその場に残ることを示します。
- `Clockwise` / `Counterclockwise` は、±π の半弧に沿って 2 つの点を入れ替えます。
- `CyclicReplace` は、3 つの数字を互いのスロットへ回転移動させます。

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    PURPLE,
    RED,
    YELLOW,
    DEGREES,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Dot,
    MathTex,
    Scene,
    Text,
    VGroup,
    smooth,
)
# 以下の 5 つのクラスは RTM のエクスポートリストにはありません。同梱の ManimCE とともに real_time_manim からインポートしてください。テスト済みで動作します
from real_time_manim import (
    ClockwiseTransform,
    CounterclockwiseTransform,
    CyclicReplace,
    Swap,
    TransformFromCopy,
)
from real_time_manim.vulkan_bind import (
    MLWindow,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_04_Swapping_and_Copy_Transforms(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # params w / h / hidden
        win.scene = self                          # param win.scene

        title = Text("Swapping / copy transforms", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. Swap: 2 つのオブジェクトが弧に沿って入れ替わる ---
        lab1 = VGroup(
            Text("Swap(a, b, path_arc=180 * DEGREES,", font_size=30, color=GREY_B),
            Text("     run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        a = Text("A", font_size=52, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        b = Text("B", font_size=52, color=GREEN).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(a, b)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Swap(a, b, path_arc=180 * DEGREES, run_time=1.2), run_time=1.2)   # params *mobjects / path_arc ✓
        # 注意: RTM では、self.add でシーンに追加したオブジェクトは、それぞれ個別に FadeOut する必要があります
        #     （VGroup のフェードは win.play アニメーションで追加されたメンバーにのみ影響します）。
        #     そのため、ここでは 1 つずつフェードアウトさせています。
        win.play(FadeOut(lab1), FadeOut(a), FadeOut(b), run_time=0.5)

        # --- 2. TransformFromCopy: 元のオブジェクトは残り、ターゲットが湧き出る ---
        lab2 = Text("TransformFromCopy(eq1, eq2, run_time=1.2, rate_func=smooth)",
                    font_size=28, color=GREY_B).next_to(title, DOWN, buff=0.4)
        eq1 = MathTex("x = 1").move_to(LEFT * 3.2 + DOWN * 1.3)
        eq2 = MathTex("x^2 = 1").move_to(RIGHT * 3.2 + DOWN * 1.3)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(Write(eq1), run_time=0.6)
        win.play(TransformFromCopy(eq1, eq2, run_time=1.2, rate_func=smooth), run_time=1.2)   # param ✓（元のオブジェクトは残る）
        win.play(FadeOut(lab2), FadeOut(eq1), FadeOut(eq2), run_time=0.5)

        # --- 3. ClockwiseTransform: 点が時計回りの半弧に沿って入れ替わる ---
        lab3 = Text("ClockwiseTransform(p, q.copy(), path_arc=-np.pi)",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        p = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.2 + DOWN * 1.3)
        q = Dot(radius=0.16, color=ORANGE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p, q)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(ClockwiseTransform(p, q.copy(), path_arc=-np.pi, run_time=1.2), run_time=1.2)   # param path_arc ✓
        win.play(FadeOut(lab3), FadeOut(p), FadeOut(q), run_time=0.5)

        # --- 4. CounterclockwiseTransform: 反時計回りの半弧に沿って入れ替わる（(3) と逆方向） ---
        lab4 = VGroup(
            Text("CounterclockwiseTransform(p2, q2.copy(),", font_size=30, color=GREY_B),
            Text("                           path_arc=np.pi)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        p2 = Dot(radius=0.16, color=RED).move_to(LEFT * 3.2 + DOWN * 1.3)
        q2 = Dot(radius=0.16, color=PURPLE).move_to(RIGHT * 3.2 + DOWN * 1.3)
        self.add(p2, q2)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(CounterclockwiseTransform(p2, q2.copy(), path_arc=np.pi, run_time=1.2), run_time=1.2)   # param ✓
        win.play(FadeOut(lab4), FadeOut(p2), FadeOut(q2), run_time=0.5)

        # --- 5. CyclicReplace: 3 つのオブジェクトが互いのスロットへ回転移動する ---
        lab5 = VGroup(
            Text("CyclicReplace(c1, c2, c3,", font_size=30, color=GREY_B),
            Text("              path_arc=90 * DEGREES, run_time=1.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        c1 = Text("1", font_size=48, color=BLUE).move_to(LEFT * 3.5 + DOWN * 1.3)
        c2 = Text("2", font_size=48, color=GREEN).move_to(DOWN * 1.3)
        c3 = Text("3", font_size=48, color=ORANGE).move_to(RIGHT * 3.5 + DOWN * 1.3)
        self.add(c1, c2, c3)
        win.play(FadeIn(lab5, shift=DOWN), run_time=0.4)
        win.play(CyclicReplace(c1, c2, c3, path_arc=90 * DEGREES, run_time=1.4), run_time=1.4)   # param ✓

        win.play(FadeOut(title), FadeOut(lab5),
                 FadeOut(c1), FadeOut(c2), FadeOut(c3), run_time=0.6)
        win.close()                                 # param win.close()
```

このコードの動作: 5 つのセグメントで 5 種類の「スワップ / コピー」を示します。

- (1) `Swap(a, b, path_arc=180°)` は、A と B を半弧に沿って入れ替えます。
- (2) `TransformFromCopy` は、元の `x = 1` から「コピー」し、そこから `x^2 = 1` を湧き出させます。元のオブジェクトは左側にそのまま残ります。
- (3) (4) 2 つの点が、時計回り / 反時計回りの半弧に沿って互いの位置へ飛びます（逆方向の対称な経路）。
- (5) `CyclicReplace` は、1 を 2 の位置へ、2 を 3 の位置へ、3 を 1 の位置へ送り、3 つすべてが同時に 90° の弧を描いて回転します。

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/04-Swapping-and-Copy-Transforms.mp4" controls width="560"></video>

> 注意: これら 5 つのクラスはいずれも RTM のエクスポートリストにありません。`real_time_manim` からインポートするだけで使用できます。テストでは正常に動作します。
>
> このサンプルには、RTM 側の注意点が 2 つあります。
>
> - `self.add` でシーンに追加したオブジェクトは、**それぞれ個別に `FadeOut` する必要があります**（VGroup のフェードは `win.play` アニメーションで追加されたメンバーにのみ影響します。`self.add` で直接追加したオブジェクトは、1 つのグループにまとめてもフェードしません）。
> - `Clockwise` / `CounterclockwiseTransform` の弧の向きを反転するには、`path_arc` を変更するだけです。このサンプルでは、弧が目に見えるように、ドキュメント化された既定値 ±π を明示的に渡しています。

関連: [Core Transform](01-Transform-Core.md) · [コピーとフェードスルーのトレードオフについては、フェードスルーのページを参照](05-Fade-Through-Transforms.md) · [The Grow family](../Growth/01-The-Grow-Family.md)