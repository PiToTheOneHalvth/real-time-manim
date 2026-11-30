# 確率と標本空間 SampleSpace

RTM は汎用ベクトルフォールバックレンダラーを使用します（2026-10-11 の実レンダリングで検証済み。フォールバックは正しく描画されます）。実際にはハンドブックのセクション9にはエントリが `SampleSpace` のみ（`Tree` や `Bayes` などの他の確率 mobject は含まれていません）。

## SampleSpace

`SampleSpace(height=3, width=3, fill_color=DARK_GREY, fill_opacity=1, stroke_width=0.5, stroke_color=LIGHT_GREY, default_label_scale_val=1)`

2D の長方形の「標本空間」ブロック（確率の動画で使用されるボックス）。確率リストによって水平/垂直にサブブロックへ分割でき、ブレースとテキストラベルを付けることができます。`Rectangle` のサブクラスであり、`sample_space[i]` で i 番目のブロックをインデックス参照できます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `height` / `width` | `float` | `3` / `3` | サイズ |
| `fill_color` | `ParsableManimColor` | `DARK_GREY` | 塗りつぶし色 |
| `fill_opacity` | `float` | `1` | 不透明度 |
| `stroke_width` | `float` | `0.5` | ストローク幅 |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | ストローク色 |
| `default_label_scale_val` | `float` | `1` | ラベルのスケール係数 |

## メソッド概要

| メソッド | シグネチャ | 頻度 | 目的 |
| --- | --- | --- | --- |
| `add_title` | `(title="Sample space", buff=0.25) -> None` | 🟡 | `Tex` タイトルを上に追加します（幅が広すぎる場合はボックス幅に自動縮小されます） |
| `divide_horizontally` | `(*args, **kwargs) -> None` | 🟡 | 水平方向に分割します。結果は `horizontal_parts` に格納され、自身に `add` されます |
| `divide_vertically` | `(*args, **kwargs) -> None` | 🟡 | 垂直方向に分割します。結果は `vertical_parts` に格納されます |
| `get_horizontal_division` | `(p_list, colors=[GREEN_E, BLUE_E], vect=DOWN) -> VGroup` | ⚪ | 水平方向のピースを生成するだけで追加はしません |
| `get_vertical_division` | `(p_list, colors=[MAROON_B, YELLOW], vect=RIGHT) -> VGroup` | ⚪ | 垂直方向のピースを生成するだけで追加はしません |
| `get_division_along_dimension` | `(p_list, dim, colors, vect) -> VGroup` | ⚪ | 汎用分割（`dim`: 0=垂直、1=水平） |
| `complete_p_list` | `(p_list) -> list[float]` | ⚪ | 確率の合計が1未満の場合、残りを自動的に補完します |
| `add_label` | `(label) -> None` | ⚪ | ラベル文字列を `self.label` に記録します（mobject は作成しません） |
| `get_side_braces_and_labels` | `(labels, direction=LEFT, **kwargs) -> VGroup` | 非対応 | `horizontal_parts` にブレースとラベルを追加します。**上流の manim 0.21 にはバグがあり、呼び出すとクラッシュします**（下記参照） |
| `get_top_braces_and_labels` | `(labels, **kwargs) -> VGroup` | 非対応 | 上記と同様（`vertical_parts` の上部にブレースを追加します） |
| `get_bottom_braces_and_labels` | `(labels, **kwargs) -> VGroup` | 非対応 | 上記と同様（下部） |
| `get_subdivision_braces_and_labels` | `(parts, labels, direction, buff=0.1, min_num_quads=1) -> VGroup` | 非対応 | 3つの汎用バージョンです。クラッシュの原因です（下記参照） |

> **上記4つの「ブレース+ラベル」ヘルパーはすべて manim 0.21 では使用できません**（両エンジンで同一）:
> `get_subdivision_braces_and_labels` は `min_num_quads` を `Brace(...)` に渡します
> （`manim/mobject/graphing/probability.py:159`）が、0.21 の `Brace` にはその正式な引数がもうなく、
> `TypeError: Mobject.__init__() got an unexpected keyword argument 'min_num_quads'` が発生します。
> ブレースラベルを取得するには、**`Brace(part, direction)` + `brace.get_text(...)` で自分で行ってください**。これはこのページのサンプルがまさに行っている方法です。
| `add_braces_and_labels` | `() -> None` | ⚪ | 既に生成されたブレースとラベルを自身に結合します |

## 引数（分割用）

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `p_list` | `float \| Iterable[float]` | 必須 | 各ブロックの割合（合計が1未満の場合、`1-sum` を自動補完します） |
| `colors` | `Sequence[ParsableManimColor]` | メソッド表参照 | 色スキーム（`color_gradient` が適用されます） |
| `vect` | `Vector3D` | メソッド表参照 | 分割/ラベルの方向 |
| `labels` | `list[str \| VMobject]` | 必須 | 各ブロックのラベル |
| `buff` | `float` | `0.1` | ブレースのバッファ |
| `min_num_quads` | `int` | `1` | ブレースの分割セグメント数 |

## サンプル1: `divide_vertically` + ブレースラベル

`divide_vertically(p_list, colors, vect)` は確率リストによってボックスを垂直方向に複数のブロックへ分割します。結果は `poly.vertical_parts` に格納され、自身に `add` されます。`poly[i]` でも i 番目のブロックを直接インデックス参照できます。このサンプルでは 0.37 / 0.13 / 0.50 の3つのブロックに分割し、最初と最後のブロックに `Brace` と値ラベルを付けます。

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class VerticalDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimウィンドウ "self" をRTMウィンドウ "win" にバインド
        title = Text("09-SampleSpace", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        poly = SampleSpace(width=2, height=2, stroke_width=5, fill_opacity=0.1)   # 標本空間ボックス
        poly.divide_vertically(   # "divide_vertically": 確率リストで垂直分割
            p_list=np.array([0.37, 0.13, 0.5]),   # 引数 "p_list": 各ブロックの割合（合計が1未満なら残りを自動補完）
            colors=[BLACK, WHITE, GRAY],   # 引数 "colors": 色スキーム（自動でグラデーション適用）
            vect=RIGHT)   # 引数 "vect": 分割方向
        poly.add_title("Sample space")   # "add_title": ボックスの上にタイトル
        win.play(Create(poly), run_time=0.8)   # ボックスと分割ブロックを描画
        win.play(Wait(0.5))   # 0.5秒待機

        b0 = Brace(poly.vertical_parts[0], LEFT)   # ブロック0の左側にブレースを付ける
        t0 = b0.get_text("0.37")   # "get_text": ブレースの横のラベル
        b2 = Brace(poly.vertical_parts[2], RIGHT)   # 右端ブロックの右側に付ける
        t2 = b2.get_text("0.50")
        win.play(FadeIn(b0), FadeIn(t0), run_time=0.4)   # 2つのラベルが順番にフェードイン
        win.play(FadeIn(b2), FadeIn(t2), run_time=0.4)
        win.play(Wait(0.6))   # 0.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作:

- `divide_vertically` は `p_list` の比率に従って幅を分割します。`colors` は3エントリのみなので、各ブロックに1色（3ブロックを超えると `color_gradient` で補間されます）。
- `add_title` は `Tex` でボックスの上にタイトルを書きます（幅が広すぎる場合はボックス幅に自動縮小されます）。
- ブレースは `vertical_parts[i]` の左/右に取り付けられた標準の `Brace` で、`get_text` がその横のラベル行を提供します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-basic.mp4" controls width="560"></video>

> 注意:
>
> - `add_title` は内部で `Tex(title)` を使用するため、**タイトルに `_` を入れないでください**（数式モードの下付き文字になり、`Missing $ inserted` エラーが発生します）。アンダースコアを表示するには、エスケープするか代わりに `Text` を使用してください。
> - `p_list` の合計が1以下である限り、`complete_p_list` が不足分を最後のブロックに自動的に補完します。

## サンプル2: `divide_horizontally` + 不足分の自動補完

`divide_horizontally` は同じロジックの水平バージョンです。結果は `grid.horizontal_parts` に格納されます。このサンプルでは `[0.4, 0.25]` のみを与え、残りの 0.35 が3番目のブロックとして自動的に補完されます。

```python
import numpy as np
from real_time_manim import (
    BLACK, BLUE_E, Brace, Create, DOWN, FadeIn, GRAY, GREEN_E, GREY_B, LEFT,
    RIGHT, SampleSpace, Scene, Text, UP, WHITE, YELLOW, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HorizontalDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimウィンドウ "self" をRTMウィンドウ "win" にバインド
        title = Text("09-divide_horizontally", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        grid = SampleSpace(height=2.5, width=3, fill_opacity=0.6)   # より平たい標本空間
        grid.divide_horizontally(   # "divide_horizontally": 確率リストで水平分割
            p_list=[0.4, 0.25],   # 2ブロックのみ = 0.65; 残り0.35はcomplete_p_listで3番目のブロックに補完
            colors=[GREEN_E, BLUE_E],
            vect=DOWN)   # 引数 "vect": 分割方向
        grid.add_title("horizontal division")   # タイトルは分割方法を示す（Tex内に `_` を入れない）
        win.play(Create(grid), run_time=0.8)   # 3つのブロックを描画
        win.play(Wait(0.5))   # 0.5秒待機

        labels = ["0.40", "0.25", "0.35"]
        braces = [Brace(grid.horizontal_parts[i], LEFT) for i in range(3)]   # 各行の左側にブレース
        texts = [braces[i].get_text(labels[i]) for i in range(3)]
        win.play(*[FadeIn(b) for b in braces], run_time=0.4)   # 3つのブレースが同時にフェードイン
        win.play(*[FadeIn(t) for t in texts], run_time=0.4)   # 3つのラベルが同時にフェードイン
        win.play(Wait(0.6))   # 0.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 水平分割後、`horizontal_parts` は上から下に配置されます。`colors=[GREEN_E, BLUE_E]` は2色のみなので、3つのブロックはグラデーションで色付けされます。`complete_p_list` が1未満の部分を末尾に補完するため、3番目のブロックのラベルは自動計算された `0.35` になります。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/09-Probability-and-SampleSpace-horizontal.mp4" controls width="560"></video>

> 注意:
>
> - `horizontal_parts[i]` は**サブブロック mobject** なので、直接 `Brace` を付けたり、色を変えたり、アニメーションさせることができます。
> - `parts.braces` と `parts.labels` は、これら4つのヘルパーを通した場合にのみ書き込まれます（0.21では壊れています）。

関連: [棒グラフ BarChart](08-BarChart.md) · [コンテナとグループ化](../04-Shapes-and-Text/06-Containers-and-Grouping.md) · [ブール演算](../04-Shapes-and-Text/05-Boolean-Operations.md)
