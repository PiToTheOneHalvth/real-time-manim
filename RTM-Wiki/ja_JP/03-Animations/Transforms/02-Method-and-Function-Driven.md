# メソッド駆動および関数駆動の変形

ターゲットを手書きする代わりに、「メソッド / 関数を呼び出す」ことを直接アニメーションに変換します。オブジェクトをコピーし、そのコピーに対して呼び出しを実行し、元のオブジェクトをその状態へ補間します。`Transform`（「先にターゲットを設定する」）より1ステップ少なくなります。

## 引数

### ApplyMethod

```python
ApplyMethod(method, *args, **kwargs)
```

「mobject メソッドを呼び出す」ことをアニメーションに変換します。内部的にはオブジェクトをコピーし、そのコピーに対して `method(*args)` を実行してターゲットを取得し、元のオブジェクトをその状態へ補間します。**バインドされたメソッドを渡す必要があり、そのメソッドは mobject を返す必要があります**。`sq.shift(RIGHT)`（既に呼び出されたもの）と書くと `ValueError` が発生します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `method` | `Callable`（バインドされたメソッド） | —（必須） | 例：`sq.shift`、`sq.set_color`、`sq.rotate` |
| `*args` | any | — | メソッドに渡される位置引数。**最後のスロットには辞書を保持でき**、メソッドのキーワード引数として扱われます。 |
| `**kwargs` | … | — | `Transform`/`Animation` に転送されます（`run_time`、`rate_func`、`path_arc`…）。 |

> **戻り値**: `ApplyMethod` インスタンス（`ApplyMethod(Transform)` のサブクラス）。

### ApplyFunction

```python
ApplyFunction(function, mobject, **kwargs)
```

任意の**純粋関数** `mobject copy -> mobject` をアニメーションに変換します（`ApplyMethod` より自由度が高い）。戻り値が `Mobject` でない場合は `TypeError` が発生します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[Mobject], Mobject]` | —（必須） | mobject のコピーを受け取り、新しい mobject を返します。 |
| `mobject` | `Mobject` | —（必須） | 変形されるオブジェクト。 |
| `**kwargs` | … | — | `Transform`/`Animation` の共通引数。 |

> **戻り値**: `ApplyFunction` インスタンス（`ApplyFunction(Transform)` のサブクラス）。

### ApplyPointwiseFunction

```python
ApplyPointwiseFunction(function, mobject, run_time=3.0, **kwargs)
```

各**点**に `point -> point` 関数を適用し（内部的に `mobject.apply_function` を呼び出す）、形状を変形・屈曲させます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | —（必須） | 座標から座標への関数。 |
| `mobject` | `Mobject` | —（必須） | 変形されるオブジェクト。 |
| `run_time` | `float` | `3.0` | 継続時間（定数 `DEFAULT_POINTWISE_FUNCTION_RUN_TIME`）。 |
| `**kwargs` | … | — | `Transform`/`Animation` の共通引数。 |

> **戻り値**: `ApplyPointwiseFunction` インスタンス（`ApplyPointwiseFunction(ApplyMethod)` ← `Transform` のサブクラス）。

## サンプル

#### サンプル: ApplyMethod / ApplyFunction / ApplyPointwiseFunction

ページ固有のサンプル（`../../../en_US/03-Animations/Transforms/assets/RTM code/02-Method-and-Function-Driven.py`）は4つの使用方法をカバーします：

- `ApplyMethod`、2つのセグメント：バインドされたメソッド + 位置引数 + `run_time` / `path_arc` / `rate_func` の転送、および最後の `*args` スロットの辞書をメソッドのキーワード引数 `{'about_edge': UP}` として使用。
- `ApplyPointwiseFunction`、1つのセグメント：`run_time=1.5` でデフォルトの3.0を上書きし、点ごとに波へ変形。
- `ApplyFunction`、1つのセグメント：純粋関数、コピーから新しいオブジェクトへ。

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    RED,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Scene,
    Square,
    Text,
    VGroup,
    smooth,
)
# ApplyMethod / ApplyFunction / ApplyPointwiseFunction は RTM のエクスポートリストに含まれていません；
# real_time_manim（バンドルされているネイティブ ManimCE バージョン）からインポートしてください；テスト済みで、win.play で問題なく再生されます
from real_time_manim import ApplyFunction, ApplyMethod, ApplyPointwiseFunction
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
    Write,
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02_Method_and_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # パラメータ w / h / hidden
        win.scene = self                          # パラメータ win.scene

        title = Text("Method / function-driven transforms", font_size=44, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        m = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to(LEFT * 4.0 + DOWN * 1.2)

        # --- 1. ApplyMethod: バインドされたメソッド + 位置引数 + **kwargs ---
        lab1 = VGroup(
            Text("ApplyMethod(m.shift, RIGHT * 4.5,", font_size=30, color=GREY_B),
            Text("            run_time=1.1, path_arc=0.6)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Create(m), run_time=0.5)
        win.play(                                   # 「メソッドを呼び出す」ことをアニメーションに変換
            ApplyMethod(m.shift, RIGHT * 4.5,       # パラメータ method + *args ✓（バインドされたメソッド + 位置引数）
                        run_time=1.1,               # パラメータ run_time ✓
                        path_arc=0.6,               # パラメータ path_arc ✓（**kwargs は Transform に転送）
                        rate_func=smooth),          # パラメータ rate_func ✓
            run_time=1.1,
        )
        win.play(FadeOut(lab1), run_time=0.45)

        # --- 2. ApplyMethod: 最後の *args スロットの辞書はメソッドのキーワード引数として扱われる ---
        lab2 = Text("ApplyMethod(m.scale, 1.5, {'about_edge': UP})",
                    font_size=30, color=GREY_B).next_to(title, DOWN, buff=0.4)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(                                   # 上端を固定してスケール（about_edge=UP はコピーにのみ適用）
            ApplyMethod(m.scale, 1.5, {'about_edge': UP}, run_time=1.0),
            run_time=1.0,
        )
        win.play(FadeOut(lab2), run_time=0.45)

        # --- 3. ApplyPointwiseFunction: 各点が独自の動きをする ---
        lab3 = VGroup(
            Text("ApplyPointwiseFunction(lambda p: p +", font_size=30, color=GREY_B),
            Text("  0.5 * np.sin(p[1] * 2) * RIGHT, m,", font_size=30, color=GREY_B),
            Text("  run_time=1.5)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.3)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(                                   # 各点が自身の y 座標に応じて水平にシフト -> 正方形が波になる
            ApplyPointwiseFunction(lambda p: p + 0.5 * np.sin(p[1] * 2) * RIGHT, m,
                                   run_time=1.5),    # パラメータ run_time ✓（デフォルト 3.0）
            run_time=1.5,
        )
        win.play(FadeOut(lab3), run_time=0.45)

        # --- 4. ApplyFunction: 任意の純粋関数（コピー -> 新しいオブジェクト） ---
        lab4 = VGroup(
            Text("ApplyFunction(lambda m: m.scale(0.6)", font_size=30, color=GREY_B),
            Text("  .set_color(GREEN), m, run_time=1.1)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        win.play(FadeIn(lab4, shift=DOWN), run_time=0.4)
        win.play(                                   # 純粋関数：コピーを受け取り、新しいオブジェクトを返す
            ApplyFunction(lambda m: m.scale(0.6).set_color(GREEN), m, run_time=1.1),
            run_time=1.1,
        )

        win.play(FadeOut(VGroup(title, lab4, m)), run_time=0.6)
        win.close()                                 # パラメータ win.close()
```

このコードの動作：同じ青い正方形が4つの異なる方法で「別の形に変えられる」。

- (1) `ApplyMethod(m.shift, RIGHT * 4.5)` で、0.6ラジアンの弧に沿って右に移動する。
- (2) 次に `ApplyMethod(m.scale, 1.5, {'about_edge': UP})` で上端を固定してスケールする（最後の辞書は `scale` にそのまま渡される）。
- (3) `ApplyPointwiseFunction` で各点を自身の y 座標に応じて水平にシフトし、正方形を波に変形する。
- (4) 最後に、`ApplyFunction` の純粋関数でコピーを0.6倍にスケールし、緑色にする。

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02-Method-and-Function-Driven.mp4" controls width="560"></video>

> 注意: `ApplyMethod` / `ApplyFunction` / `ApplyPointwiseFunction` は **RTM のエクスポートリストには含まれません**。`real_time_manim` から直接インポートし、テストでは `win.play(...)` で問題なく再生されます。
>
> - `ApplyMethod` の引数を `sq.shift(RIGHT)` と書かないでください。それは既に呼び出された戻り値であり、バインドされたメソッドではないため `ValueError` が発生します。正しい形は `m.shift`（括弧なし）です。
> - `ApplyPointwiseFunction` のデフォルトの `run_time` は3.0（`DEFAULT_POINTWISE_FUNCTION_RUN_TIME`）で、他のアニメーションより明らかに長いです。サンプルでは明示的に1.5に上書きしています。

関連: [コア Transform](01-Transform-Core.md) · [さらに関数駆動の変形](02b-More-Function-Driven.md) · [状態保存 / その場でスタイル](03-Saving-State-and-Style-Transform.md)