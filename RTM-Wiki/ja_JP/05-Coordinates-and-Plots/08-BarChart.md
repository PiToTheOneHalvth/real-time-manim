# 棒グラフ BarChart

RTM は汎用ベクターフォールバックレンダラーを使用します（2026-10-11 の実レンダリングで確認。フォールバックは正しく描画されます）。棒グラフは `Axes` を継承するため、`c2p`、`plot`、`get_area`、`x_axis_config` / `y_axis_config` がすべて利用可能です。

## BarChart

`BarChart(values, bar_names=None, y_range=None, x_length=None, y_length=None, bar_colors=["#003f5c", "#58508d", "#bc5090", "#ff6361", "#ffa600"], bar_width=0.6, bar_fill_opacity=0.7, bar_stroke_width=3, **kwargs)`

構築時にバーが配置され、y 軸に数値、x 軸に `bar_names` ラベルが自動的に追加されます。内部的には `x_range=[0, len(values), 1]` と `tips=False` が固定されており、x 軸の既定値は `font_size=24` と `label_constructor=Tex` です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `values` | `MutableSequence[float]` | 必須 | 各バーの値。**負の値でもよい** |
| `bar_names` | `Sequence[str] \| None` | `None` | x 軸ラベル。`values` より短くても問題ありません。**`values` より長いと範囲外インデックスになります**。負のバーのラベルは自動的に軸の上に配置されます |
| `y_range` | `Sequence[float] \| None` | 自動 `[min(0,min(v)), max(0,max(v)), round(max(v)/y_length, 2)]` | y 軸の範囲と刻み。2 タプルを渡すと刻みは自動的に補われます |
| `x_length` | `float \| None` | `min(len(values), frame_width-2)` | x 軸の長さ |
| `y_length` | `float \| None` | `frame_height - 4` (=4) | y 軸の長さ |
| `bar_colors` | `Iterable[str]` | 5 色パレット（シグネチャ参照） | バーの色。長さが `values` と異なる場合は自動的にグラデーションを補間します。**リストで指定する必要があります**（`str` を渡すと v0.17 以降では削除され、警告されます） |
| `bar_width` | `float` | `0.6` | バーの幅（0〜1、セルの割合） |
| `bar_fill_opacity` | `float` | `0.7` | 塗りの不透明度 |
| `bar_stroke_width` | `float` | `3` | バーのストローク幅 |
| `**kwargs` | — | — | `Axes` に転送されます: `x_axis_config`、`y_axis_config`、`y_range` など。 |

主な属性: `bars` (`VGroup[Rectangle]`)、`values`、`bar_names`、`bar_colors`、`x_labels`、`bar_labels`。

## BarChart.get_bar_labels

`BarChart.get_bar_labels(color=None, font_size=24, buff=0.25, label_constructor=Tex) -> VGroup`

各バーの上端に値ラベルを追加します（正のバーでは上、負のバーでは下）。**返すだけで、自動的には追加しません**。自分で `self.add(...)` を呼び出す必要があります。また、`chart.bar_labels` には書き戻しません（この属性は構築時には `None` です）。戻り値は変数に保存してください。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | `ParsableManimColor \| None` | `None`（バーの塗り色に従います） | ラベルの色 |
| `font_size` | `float` | `24` | フォントサイズ |
| `buff` | `float` | `0.25` | バーからの距離 |
| `label_constructor` | `type[MathTex]` | `Tex` | テキストクラス（数式フォントにするには `MathTex` を渡します） |

## BarChart.change_bar_values

`BarChart.change_bar_values(values, update_colors=True) -> None`

**バーの高さをその場で更新します**（チャートを再構築しません）。これは「値の成長」アニメーション（`Transform` / `always_redraw`）の中心的なメソッドです。新しい `values` の長さは古いものと同じである必要はありません（余分なエントリは無視されます）。古い高さが 0 だったバーは再構築されます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `values` | `Iterable[float]` | 必須 | 新しいバーの値 |
| `update_colors` | `bool` | `True` | `bar_colors` のグラデーションを再適用するかどうか |

## サンプル 1: 構築 + `get_bar_labels`

構築時にはバーが配置され、y 軸に数値、x 軸に `bar_names` ラベルが自動的に追加されます。さらに `get_bar_labels` はバー上端の値ラベルを**返します**。このサンプルでは負の数を含む `values` を使い、負のバーが自動的に下向きになるようにしています。また、`y_range` を 2 タプルのみで渡し、刻みが自動的に補われるようにしています。

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BasicDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM ウィンドウを作成
        win.scene = self   #「self」という名前の manim ウィンドウを「win」という名前の RTM ウィンドウにバインド
        title = Text("08-BarChart", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=0.5)   #タイトルを書き出す

        chart = BarChart(values=[-4, 6, -2, 3],   #引数 "values": 負の値でも可。負のバーは自動的に下向き
                         bar_names=["one", "two", "three", "four"],   #引数 "bar_names": x 軸ラベル
                         y_range=[-7, 9, 2],   #引数 "y_range": 2 タプルで刻みが自動的に補われる
                         y_length=5.5, x_length=10,   #両軸の画面上の長さ
                         x_axis_config={"font_size": 24})   #Axes に転送: x 軸目盛りのフォントサイズ
        labels = chart.get_bar_labels(color=WHITE, font_size=24)   #"get_bar_labels": バー上端の値ラベル（返すだけ。自分で追加）
        win.play(FadeIn(chart), run_time=0.8)   #座標系全体とバーがフェードイン
        win.play(FadeIn(labels), run_time=0.4)   #値ラベルがフェードイン
        win.play(Wait(0.8))   #0.8 秒待つ
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作:

- `BarChart` は `Axes` を継承します。構築時に `values` を `Rectangle` の列（`chart.bars`）に変換し、負のバーは下向きに描画されます。y 軸の目盛り数値と x 軸の `bar_names` ラベルは同時に生成されます（`label_constructor` の既定は `Tex`）。
- `get_bar_labels()` は次に、各バーの上端（負のバーでは下端）に値ラベルの `VGroup` を生成します。**返すだけで、自動的には画面に何も配置しません**。サンプルでは明示的に `FadeIn(labels)` しています。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-basic.mp4" controls width="560"></video>

> 注意:
>
> - `bar_names` が `values` より**長いと範囲外インデックスになります**（短い分には問題ありません）。
> - `get_bar_labels` の戻り値は `chart.bar_labels` に書き戻されません（この属性は構築時には `None` です）。画面に表示する前に自分で変数に保存してください。

## サンプル 2: `change_bar_values` でバーの高さをその場で変更

`change_bar_values(values)` はチャートを再構築せずに**バーの高さをその場で変更します**。`.animate` で再生すると滑らかな伸縮になります。サンプルは `[3, 4, 2]` から `[7, 5, 3]`、さらに `[1, 2, 9]` へ変化します。

```python
from real_time_manim import (
    BarChart, DOWN, FadeIn, GREY_B, Scene, Text, UP, WHITE, YELLOW,
    Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ChangeValuesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTM ウィンドウを作成
        win.scene = self   #「self」という名前の manim ウィンドウを「win」という名前の RTM ウィンドウにバインド
        title = Text("08-change_bar_values", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=0.5)   #タイトルを書き出す

        chart = BarChart(values=[3, 4, 2],   #開始時のバーの高さ
                         bar_names=["A", "B", "C"],
                         y_range=[0, 10, 2],
                         y_length=5, x_length=9,
                         x_axis_config={"font_size": 24})
        lab = Text("chart.animate.change_bar_values(...)", font_size=24,
                   color=GREY_B).to_edge(UP).shift(DOWN * 0.9)   #タイトルの下にキャプションを配置
        win.play(FadeIn(chart), FadeIn(lab), run_time=0.8)   #座標系とキャプションが同時に表示される
        win.play(chart.animate.change_bar_values([7, 5, 3]),   #"change_bar_values": バーの高さをその場で変更
                 run_time=1.0)   #.animate による滑らかな遷移
        win.play(chart.animate.change_bar_values([1, 2, 9]),
                 run_time=1.0)   #再び変更
        win.play(Wait(0.6))   #0.6 秒待つ
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作: `change_bar_values` 自体は同期メソッドなので、直接呼び出すと次のフレームで瞬間的に切り替わるだけです。サンプルでは `chart.animate.change_bar_values(...)` としてアニメーションにラップし、バーの高さと色が 1 秒かけて連続的に補間されます。

これは「値の成長」アニメーションの中核テクニックです。`always_redraw` / `ValueTracker` と組み合わせると、フレームごとに追従できます。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/08-BarChart-changevalues.mp4" controls width="560"></video>

> 注意:
>
> - 新しい `values` の長さは古いものと**一致しなくてもかまいません**（余分なエントリは無視され、古い高さが 0 だったバーは再構築されます）。
> - `update_colors=True`（既定）は `bar_colors` のグラデーションを再適用します。

関連: [二次元座標系](02-Axes.md) · [座標変換](03-Coordinate-Conversion.md) · [面積とリーマン矩形](06-Areas-and-Riemann-Rectangles.md)