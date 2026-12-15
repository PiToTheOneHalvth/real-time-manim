# Transform Core: A を B に変える

1 つのオブジェクトを別のオブジェクトに補間する方法は、中心となる 3 つがあります。

- オブジェクト全体のモーフィング `Transform`
- 引き継ぎ式の `ReplacementTransform`
- 「先にターゲットを変更してから再生する」 `MoveToTarget`

手動でターゲットを書かない方法については、[メソッド・関数駆動の Transform](02-メソッド駆動および関数駆動の変形.md) を参照してください。

## 引数

### Transform

```python
Transform(mobject, target_mobject, path_func=None, path_arc=0, path_arc_axis=None,
          path_arc_centers=None, replace_mobject_with_target_in_scene=False, **kwargs)
```

`mobject` の点集合を `target_mobject` へ**補間**します (必要に応じて点の数 / サブモブジェクト数を自動的にパディングします)。完了すると、`mobject` はシーンに残り、すでにターゲットと同じ見た目になります。`target_mobject` はデフォルトではシーンに追加されません。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | モーフィングされるソースオブジェクト (その場で変更されます) |
| `target_mobject` | `Mobject` | — (**必須、既定値なし**) | モーフィング先。RTM 独自の `Transform` は**明示的に渡す必要があります** (`=None` の既定値はありません) |
| `path_func` | `Callable \| None` | `None` | カスタムパス関数 `(start_pts, end_pts, alpha) -> pts`。`manim.utils.paths` を参照 |
| `path_arc` | `float` | `0` | 円弧の角度 (ラジアン)。`>0` は反時計回り |
| `path_arc_axis` | `np.ndarray \| None` | `None` (→ `OUT`) | 円弧の回転軸 (3D で使用)。`None` の場合、内部的に `[0,0,1]` として扱われます |
| `path_arc_centers` | `Point3DLike \| None` | `None` | 円弧の中心。指定され、かつ `path_func` が指定されていない場合、`path_along_circles` パスが自動生成されます |
| `replace_mobject_with_target_in_scene` | `bool` | `False` | `True` の場合、完了時に `mobject` を `target_mobject` に置き換えます (ターゲットがシーンに残ります) |
| `**kwargs` | … | — | 共通の `Animation` 引数 (`run_time`, `rate_func` など) |

> **戻り値**: `Transform` インスタンス (`Transform(Animation)` のサブクラス)。

### ReplacementTransform

```python
ReplacementTransform(mobject, target_mobject, **kwargs)
```

`Transform` と同じモーフィングですが、`replace_mobject_with_target_in_scene` が `True` に固定されています。**完了するとソースオブジェクトが消え、ターゲットがシーンを引き継ぎます**。数式の導出や概念の置き換えに最初に選ばれます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | モーフィング元のオブジェクト |
| `target_mobject` | `Mobject` | — (必須) | モーフィング先。完了後にシーンに残ります |
| `**kwargs` | … | — | `Transform` にすべて転送されます (`path_arc`, `path_func`, `path_arc_centers`, `replace_mobject_with_target_in_scene` — 明示的に渡すと既定の `True` を上書きします — および共通の `Animation` 引数) |

> **戻り値**: `ReplacementTransform` インスタンス (`ReplacementTransform(Transform)` のサブクラス)。

### MoveToTarget

```python
MoveToTarget(mobject, **kwargs)
```

`mobject` を `mobject.target` ( `generate_target` の後に手動で変更したコピー) へモーフィングします。`.animate` 構文はこれの糖衣構文です。

**`target` がない場合、両バージョンとも失敗しますが、失敗の仕方が異なります**:

- ManimCE 版は構築時に `ValueError` を発生させます。
- RTM 独自版は `hasattr(mobject, "target")` をテストし、`Mobject` は**値が `None` の `.target` 属性を同梱しています**。`generate_target` を呼んでいない場合、`None` が返されるため、構築時には例外が発生せず、`begin` で `AttributeError: 'NoneType' object has no attribute 'copy'` が発生します。

**再生前に `generate_target` を呼んでおけば**、両バージョンとも安定します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — (必須) | 最初に `generate_target()` を呼び、`mobject.target` を設定する必要があります |
| `**kwargs` | … | — | 共通の `Transform` / `Animation` 引数を転送します |

> **戻り値**: `MoveToTarget` インスタンス (`MoveToTarget(Transform)` のサブクラス)。

## 例

#### サンプル: Transform / ReplacementTransform / MoveToTarget

ページ固有のサンプル (`../../../en_US/03-Animations/Transforms/assets/RTM code/01-Transform-Core.py`): `Transform` の `path_arc` 円弧パスとカスタム `path_func`、`ReplacementTransform` の「ソースが消え、ターゲットが引き継ぐ」、`MoveToTarget` の `generate_target()` フロー、それぞれ 1 セグメントずつ。ソースとターゲットは形状 / 位置 / 色が異なるため、各ステップで何が変わるかを正確に確認できます。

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
    """Custom path_func: (start_pts, end_pts, alpha) -> pts; the points arc upward while interpolating."""
    pts = start_pts + (end_pts - start_pts) * alpha
    return pts + np.array([0.0, 1.1 * np.sin(np.pi * alpha), 0.0])


class Page_01_Transform_Core(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # params w / h / hidden
        win.scene = self                          # param win.scene

        title = Text("Transform core · turn A into B", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=1.5)

        # --- 1. Transform: 文書化されたすべての引数を明示的に渡す。ソースとターゲットは形状 / 位置 / 色が異なる ---
        lab1 = VGroup(
            Text("Transform(sq, circ, path_arc=PI / 2,", font_size=30, color=GREY_B),
            Text("  path_func=None, path_arc_axis=OUT,", font_size=30, color=GREY_B),
            Text("  replace_mobject_with_target_in_scene=False)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq = Square(side_length=1.5, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        circ = Circle(radius=0.8, color=GREEN).set_fill(GREEN, 0.6).move_to(RIGHT * 2.8 + DOWN * 0.4)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.9)
        win.play(Create(sq), run_time=1.0)
        win.play(                                                    # 点集合の補間 + 円弧パス
            Transform(sq, circ,                                     # 引数 mobject / target_mobject ✓
                      path_func=None,                               # 引数 path_func=None ✓ (次のステップでカスタム関数に置き換え)
                      path_arc=PI / 2,                              # 引数 path_arc ✓ (既定の 0 以外: 90° 円弧をたどる)
                      path_arc_axis=OUT,                            # 引数 path_arc_axis ✓ (2D では常に z 軸)
                      path_arc_centers=None,                        # 引数 path_arc_centers ✓ (「実演なし」を参照)
                      replace_mobject_with_target_in_scene=False,   # 引数 ✓ (既定; 完了後ソースはシーンに残る)
                      run_time=2.4),                                # 引数 run_time / **kwargs ✓
            run_time=2.4,
        )
        win.play(FadeOut(VGroup(lab1, sq)), run_time=1.0)

        # --- 2. Transform の path_func: カスタム補間パス ---
        lab2 = VGroup(
            Text("Transform(sq2, tri, path_func=arc_up,", font_size=30, color=GREY_B),
            Text("                      run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq2 = Square(side_length=1.2, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.6 + DOWN * 1.2)
        tri = Triangle(color=RED).scale(0.8).set_fill(RED, 0.6).move_to(RIGHT * 3.2 + DOWN * 1.2)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.9)
        win.play(Create(sq2), run_time=1.0)
        win.play(                                     # 補間された点がカスタムパスに沿って上に弧を描き、その後下に戻る
            Transform(sq2, tri, path_func=arc_up, run_time=2.1),
            run_time=2.1,
        )
        win.play(FadeOut(VGroup(lab2, sq2)), run_time=1.0)

        # --- 3. ReplacementTransform: 完了時にソースが消え、ターゲットがシーンを引き継ぐ ---
        lab3 = VGroup(
            Text("ReplacementTransform(left, right,", font_size=30, color=GREY_B),
            Text("                     run_time=2.0)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        left = Text("left", font_size=44, color=BLUE).move_to(LEFT * 3.2 + DOWN * 1.2)
        right = Text("right", font_size=44, color=GREEN).move_to(RIGHT * 3.2 + DOWN * 1.2)
        self.add(left)                              # まずソースオブジェクトをシーンに配置する
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.9)
        win.play(ReplacementTransform(left, right, run_time=2.0), run_time=2.0)
        win.play(FadeOut(VGroup(lab3, right)), run_time=1.0)

        # --- 4. MoveToTarget: 最初に generate_target() を呼んで .target を設定し、それから再生する ---
        lab4 = VGroup(
            Text("sq3.generate_target(); sq3.target.shift(", font_size=30, color=GREY_B),
            Text("  RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)", font_size=30, color=GREY_B),
            Text("MoveToTarget(sq3, run_time=2.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        sq3 = Square(side_length=0.9, color=YELLOW).set_fill(YELLOW, 0.6).move_to(LEFT * 3.4 + DOWN * 1.4)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.9)
        win.play(Create(sq3), run_time=1.0)
        sq3.generate_target()                       # 引数 mobject.target ✓ (最初にターゲット状態を設定する)
        sq3.target.shift(RIGHT * 3).scale(1.6).set_fill(GREEN, 0.6)
        win.play(MoveToTarget(sq3, run_time=2.1), run_time=2.1)

        win.play(FadeOut(VGroup(title, lab4, sq3)), run_time=1.2)
        win.close()                                 # 引数 win.close()
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    fast_record_scene(
        Page_01_Transform_Core,
        out_path=os.path.join(os.path.dirname(here), "RTM output", "01-Transform-Core.mp4"),
        fps=60, hidden=True, overwrite=True, cleanup=True, verbose=True,
    )
```

このコードの動作: 4 つのセグメント。

- 最初のセグメントは、青い正方形を 90° の円弧に沿って緑の円にモーフィングします (`path_arc=PI/2`; 形状 / 位置 / 色がすべて変化し、完了後は正方形が円の形のままその場に残ります)。
- 2 番目のセグメントは、カスタム `path_func=arc_up` に置き換えます。正方形が三角形に変わるとき、補間されたすべての点が上に弧を描いてから下に戻ります。
- 3 番目のセグメントは、`ReplacementTransform` を使って左側の `left` テキストを右側の `right` テキストに変えます。ソースは単に消え、ターゲットが引き継ぎます。
- 4 番目のセグメントは、`generate_target()` を呼んでターゲット状態 (右に 3 単位移動、1.6 倍に拡大、緑で塗りつぶし) を設定し、`MoveToTarget` を一気に再生します。

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/01-Transform-Core.mp4" controls width="560"></video>

> 注意: サンプルでは、`Transform` / `ReplacementTransform` / `MoveToTarget` / `Write` は `real_time_manim.vulkan_bind` からインポートされています。RTM はこの中心的な Transform グループを独自に実装しています。`FadeIn` / `FadeOut` / `Create` と `Wait` (RTM 版) も `vulkan_bind` から来ており、通常のアニメーションクラスは `real_time_manim` から来ます。
>
> - `Transform` が完了すると、ソースオブジェクトはまだシーンにありますが、見た目はターゲットと同じになっています。
> - 「入れ替え」効果を得るには、`replace_mobject_with_target_in_scene=True` を明示的に渡すか、単に `ReplacementTransform` を直接使用します。

関連: [メソッド・関数駆動の Transform](02-メソッド駆動および関数駆動の変形.md) · [入れ替え / コピー Transform](04-スワップ-コピートランスフォーム.md) · [フェードアウト / フェードイン Transform](05-フェードアウト-フェードイン変換.md)
