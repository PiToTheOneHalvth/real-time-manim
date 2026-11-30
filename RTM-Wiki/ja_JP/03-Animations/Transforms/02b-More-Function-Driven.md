# その他の関数駆動変換（中心 / 複素 / 行列）

関数駆動ファミリーの上級エントリー：中心点のみを移動させる再配置、複素関数による等角写像、行列による線形変換。

## 引数

### ApplyPointwiseFunctionToCenter

```python
ApplyPointwiseFunctionToCenter(function, mobject, **kwargs)
```

`center -> center` 関数を**中心点**のみに適用し、結果にオブジェクト全体を `move_to` します。形状を変えずに「ルールによる再配置」を行うアニメーションに適しています。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[np.ndarray], np.ndarray]` | —（必須） | 中心 -> 新しい中心 |
| `mobject` | `Mobject` | —（必須） | 変換されるオブジェクト |
| `**kwargs` | … | — | `run_time=3.0` と共通の `Transform`/`Animation` パラメータを含みます |

> **戻り値**: `ApplyPointwiseFunctionToCenter` インスタンス（`ApplyPointwiseFunctionToCenter(ApplyPointwiseFunction)` のサブクラス）。

### ApplyComplexFunction

```python
ApplyComplexFunction(function, mobject, **kwargs)
```

オブジェクトの全点に複素関数 `z -> f(z)` を適用します（内部で `mobject.apply_complex_function` を呼び出します）。`exp`、回転、スケーリングなどの等角写像に適しています。また、`log(f(1)).imag` から回転パスの円弧を自動的に設定します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[complex], complex]` | —（必須） | 複素平面から複素平面への写像 |
| `mobject` | `Mobject` | —（必須） | 変換されるオブジェクト |
| `**kwargs` | … | — | 共通の `Transform`/`Animation` パラメータ |

> **戻り値**: `ApplyComplexFunction` インスタンス（`ApplyComplexFunction(ApplyMethod)` ← `Transform` のサブクラス）。

### ApplyMatrix

```python
ApplyMatrix(matrix, mobject, about_point=ORIGIN, **kwargs)
```

線形変換行列をオブジェクトに適用します（`2x2` または `3x3`；`2x2` は自動的に `3x3` にパディングされ、それ以外のサイズは `ValueError("Matrix has bad dimensions")` を発生させます）。せん断、伸縮、鏡映に適しています。式は `p' = (p - about_point) @ matrix.T + about_point` です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `matrix` | `np.ndarray \| list` | —（必須） | 2x2 または 3x3 の線形変換行列 |
| `mobject` | `Mobject` | —（必須） | 変換されるオブジェクト |
| `about_point` | `np.ndarray` | `ORIGIN` | 変換の原点 |
| `**kwargs` | … | — | `run_time=3.0` と共通の `Transform`/`Animation` パラメータを含みます |

> **戻り値**: `ApplyMatrix` インスタンス（`ApplyMatrix(ApplyPointwiseFunction)` のサブクラス）。

## 例

#### サンプル：ApplyPointwiseFunctionToCenter / ApplyComplexFunction / ApplyMatrix

ページ固有のサンプル（`../../../en_US/03-Animations/Transforms/assets/RTM code/02b-More-Function-Driven.py`）：各クラスごとに1セグメント、`run_time` は常に明示的に渡されます：

- 中心の再配置：`lambda c: c + UP * 2.2`、形状はそのままです。
- 複素関数による等角写像：`lambda z: np.exp(z)`。
- 2x2 せん断行列：`[[1, 1], [0, 2 / 3]]` に、非既定のアンカー `about_point=DOWN * 2.6` を加えたもの。

```python
import os

import numpy as np
from real_time_manim import (
    BLUE,
    GREEN,
    GREY_B,
    ORANGE,
    YELLOW,
    DOWN,
    LEFT,
    ORIGIN,
    UP,
    Dot,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
)
# 以下の3つのクラスはRTMのエクスポートリストに含まれていません。同梱のManimCEを使用してreal_time_manimからインポートしてください。テスト済みで動作します
# (ApplyPointwiseFunctionToCenterの__init__は、インポート時にreal_time_manim.compatによって修正されます)
from real_time_manim import ApplyComplexFunction, ApplyMatrix, ApplyPointwiseFunctionToCenter
from real_time_manim.vulkan_bind import (
    MLWindow,
    Create,
    FadeIn,
    FadeOut,
    Wait,  # noqa: F401
)
from real_time_manim.record import fast_record_scene  # noqa: F401


class Page_02b_More_Function_Driven(Scene):
    def construct(self):
        win = MLWindow(1280, 720, hidden=True)   # 引数 w / h / hidden
        win.scene = self                          # 引数 win.scene

        title = Text("More function-driven transforms: centre / complex / matrix", font_size=42, color=ORANGE).to_edge(UP)
        win.play(Write(title), run_time=0.8)

        # --- 1. ApplyPointwiseFunctionToCenter: 中心点のみが変化し、形状はそのまま ---
        lab1 = VGroup(
            Text("ApplyPointwiseFunctionToCenter(", font_size=30, color=GREY_B),
            Text("  lambda c: c + UP * 2.2, d, run_time=1.2)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        d = Dot(radius=0.16, color=YELLOW).move_to(LEFT * 3.0 + DOWN * 1.5)
        win.play(FadeIn(lab1, shift=DOWN), run_time=0.4)
        win.play(Create(d), run_time=0.4)
        win.play(                                   # 中心が与えられたルールで再配置される
            ApplyPointwiseFunctionToCenter(lambda c: c + UP * 2.2, d,
                                           run_time=1.2),   # 引数 run_time ✓ (既定値 3.0)
            run_time=1.2,
        )
        win.play(FadeOut(VGroup(lab1, d)), run_time=0.5)

        # --- 2. ApplyComplexFunction: 複素関数による等角写像（ORIGIN基準） ---
        lab2 = VGroup(
            Text("ApplyComplexFunction(lambda z: np.exp(z),", font_size=30, color=GREY_B),
            Text("                     sq, run_time=1.5)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        sq = Square(side_length=2.2, color=GREEN).set_fill(GREEN, 0.5).move_to(ORIGIN + DOWN * 0.6)
        win.play(FadeIn(lab2, shift=DOWN), run_time=0.4)
        win.play(Create(sq), run_time=0.5)
        win.play(ApplyComplexFunction(lambda z: np.exp(z), sq,   # 引数 function + mobject ✓
                                      run_time=1.5), run_time=1.5)
        win.play(FadeOut(VGroup(lab2, sq)), run_time=0.5)

        # --- 3. ApplyMatrix: カスタムアンカーを中心とする2x2線形変換 ---
        lab3 = VGroup(
            Text("ApplyMatrix([[1, 1], [0, 2 / 3]], txt,", font_size=30, color=GREY_B),
            Text("  about_point=DOWN * 2.6, run_time=1.4)", font_size=30, color=GREY_B),
        ).arrange(DOWN, buff=0.12).next_to(title, DOWN, buff=0.35)
        txt = Text("Hello", font_size=48, color=BLUE).move_to(LEFT * 1.6 + DOWN * 1.0)
        win.play(FadeIn(lab3, shift=DOWN), run_time=0.4)
        win.play(Write(txt), run_time=0.6)
        win.play(                                   # p' = (p - about_point) @ matrix.T + about_point
            ApplyMatrix([[1, 1], [0, 2 / 3]], txt,   # 引数 matrix ✓ (2x2は自動的に3x3にパディングされる)
                        about_point=DOWN * 2.6,      # 引数 about_point ✓ (非既定のORIGIN)
                        run_time=1.4),               # 引数 run_time ✓ (既定値 3.0)
            run_time=1.4,
        )

        win.play(FadeOut(VGroup(title, lab3, txt)), run_time=0.6)
        win.close()                                 # 引数 win.close()
```

このコードの動作：3つのセグメント、それぞれが1種類の「関数駆動」変換を実行します。

- (1) 黄色い点の中心が `c + UP * 2.2` のルールで再配置されます。点自体は拡大縮小や歪みを受けず、全体として単に上方に平行移動します。
- (2) 緑の正方形がORIGIN基準の `exp(z)` 等角写像を受けます。直線の辺は弧に曲がり、全体が右上に広がります。
- (3) `Hello` テキストがせん断行列 `[[1, 1], [0, 2/3]]` で変換されます。水平方向に右へせん断され、垂直方向に圧縮されます。アンカーがフレームの下部（`about_point=DOWN * 2.6`）にあるため、テキストは中心ではなく下端を基準にせん断されます。

<video src="../../../en_US/03-Animations/Transforms/assets/RTM output/02b-More-Function-Driven.mp4" controls width="560"></video>

> 注意：これらの3つのクラスはいずれもRTMのエクスポートリストには含まれていません。`real_time_manim` からインポートしてください。
>
> **`ApplyPointwiseFunctionToCenter` にはManimCE 0.21のコンストラクタに上流のバグがあります**（`super().__init__` が `mobject` を渡さないため、直接使用すると `TypeError` が発生します）。RTMは `real_time_manim.compat` がインポートされると自動的に修正します。これがサンプルコメントに「インポート時にreal_time_manim.compatによって修正される」と書かれている理由です。
>
> `ApplyMatrix` は 2x2 / 3x3 のみ受け付けます。それ以外のサイズは `ValueError("Matrix has bad dimensions")` を発生させます。

未デモ：なし — このページの3つのクラスの可視パラメータはすべて明示的に示されています。

関連：[メソッド・関数駆動変換](02-Method-and-Function-Driven.md) · [コア Transform](01-Transform-Core.md) · [状態保存 / その場でのスタイル](03-Saving-State-and-Style-Transform.md)