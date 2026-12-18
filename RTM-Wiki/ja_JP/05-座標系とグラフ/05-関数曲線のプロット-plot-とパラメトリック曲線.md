# 関数曲線のプロット（plot とパラメトリック曲線）

2種類の曲線、`y = f(x)` とパラメトリック方程式の描き方: `ax.plot` は座標系上にサンプリングしてプロットし（不連続点を宣言する `discontinuities` をサポート）、`FunctionGraph` は座標系なしで直接描画し、`plot_parametric_curve` はリサジュー図形などのパラメトリック曲線を描画します。面積/リーマン矩形は [面積とリーマン矩形](06-面積とリーマン矩形.md) に、プロットラベルは 05b/05c にあります。

> 注意: ソースには、旧チュートリアルのような `ax.get_graph(...)` や `plot_area` といったエイリアスは**ありません**。唯一の入口は `ax.plot(...)` です。

## Axes.plot

```python
def plot(self, function: Callable[[float], float], x_range: Sequence[float] | None = None,
         use_vectorized: bool = False, colorscale=None, colorscale_axis: int = 1,
         **kwargs) -> ParametricFunction
```

`x_range` に沿ってサンプリングし、`coords_to_point` を通じてスクリーン座標に変換して `ParametricFunction` を返します。`**kwargs` は `ParametricFunction` に渡されます。最もよく使うのは下の表の最後の5行です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[float], float]` | 必須 | 例: `lambda x: np.sin(x)` |
| `x_range` | `Sequence[float] \| None` | `None` = x軸全体 | `[x_min, x_max]` または `[x_min, x_max, x_step]`。`x_step` は**サンプリング刻み**（目盛りではない）で、小さいほど滑らかになるが遅くなる |
| `use_vectorized` | `bool` | `False` | 関数が配列入力を受け付ける場合に `True` にすると大幅に高速化される |
| `colorscale` | カラーシーケンス / `(color, pivot)` シーケンス \| `None` | `None` | Y値によるグラデーション彩色。**必ず `x_range` と一緒に渡す必要がある**。そうしないと `TypeError` が発生する |
| `colorscale_axis` | `int` | `1` | グラデーションが従う軸: `0`=x、`1`=y |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | 曲線の色（`**kwargs`） |
| `discontinuities` | `Iterable[float] \| None` | `None` | 不連続点のx値。例: `[-2, 2]`。指定しないと縦線が不連続点をまたいで結ばれる |
| `dt` | `float` | `1e-8` | 不連続点の周囲の許容値。通常は `0.1` と指定する |
| `use_smoothing` | `bool` | `True` | スムージングするかどうか（点が少ない場合や関数が非常に急峻な場合はオフにするとより正確になる） |
| `stroke_width` | `float` | 継承 | 線の太さ |

> **戻り値**: `ParametricFunction`。`graph.underlying_function`（元の関数）、`graph.t_min`/`graph.t_max`（サンプリング区間。`get_area` などで使用）。

#### サンプル: `discontinuities`/`dt` による不連続点の宣言

垂直漸近線を持つ同じ関数を2回描画します。不連続点を宣言していない赤いバージョンは `-2` と `2` で縦線によって「つながって」しまいます（誤った方法）。一方、`discontinuities=[-2, 2], dt=0.1` を指定した緑のバージョンは不連続点で途切れます（正しい方法）。

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlotDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("05-plot", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        ax = NumberPlane(x_range=[-3, 3, 1], y_range=[-4, 4, 1])   # グリッド付き座標系
        f = lambda x: max(-8, min(8, (x**2 - 2) / (x**2 - 4)))   # -2と2に垂直漸近線。先にyを±60にクランプ: 極付近では浮動小数点により描画できない1e14という巨大な値が生じる
        lab = Text("plot(discontinuities=[-2,2], dt=0.1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # パラメータ要約ラベル
        win.play(Create(ax), run_time=1.3)   # 座標グリッドを描画
        win.play(FadeIn(lab), run_time=0.8)   # 要約ラベルがフェードイン

        bad = ax.plot(f, color=RED)   # 不連続点を宣言していない: -2と2で縦線が「つながってしまう」
        win.play(Create(bad), run_time=1.7)   # まず誤った方法を確認
        win.play(FadeOut(bad), run_time=0.9)   # 誤った方法を削除

        good = ax.plot(f, discontinuities=[-2, 2], dt=0.1,   # 引数 "discontinuities" / "dt": 不連続点と許容値を宣言
                       color=GREEN, use_smoothing=False)   # 引数 "use_smoothing": 急峻な区間でスムージングをオフにするとより正確
        win.play(Create(good), run_time=2.0)   # 次に正しい方法を確認
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 最初に「不連続点を宣言していない」赤いバージョンを描画します。漸近線の片側ではサンプルが正、反対側では負になり、それらを直線が結んでフレームを横切る縦線になります。これが典型的な誤った方法です。`FadeOut` で削除した後、緑のバージョンを描画します。`discontinuities=[-2, 2]` が2つの不連続点を宣言し、`dt=0.1` がスキップの許容値を与えるため、曲線は不連続点で実際に途切れます。さらに急峻な区間で `use_smoothing=False` にすることで、ベジェ平滑化が鋭い角を丸めてしまうのを防ぎます。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-plot.mp4" controls width="560"></video>

> 注意:
>
> - **漸近関数はy値に上限を持たせる必要があります**（サンプル内の `max(-60, min(60, ...))`）。極の近くでは浮動小数点によって `1e14` のオーダーの巨大な値が生成され、それを直接描画すると必ず失敗します。
> - `dt` の既定値 `1e-8` は小さすぎます。実際には `0.1` と記述してください。

## FunctionGraph

```python
def __init__(self, function: Callable[[float], Any], x_range: tuple | None = None,
             color: ParsableManimColor = PURE_YELLOW, **kwargs) -> None:
```

座標系なしで `y = f(x)` を直接描画します（既定では画面全体の幅に広がります）。「2つの関数の比較」など、軸を表示しないシーンに適しています。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Any]` | 必須 | `lambda t: np.cos(t)` |
| `x_range` | `tuple \| None` | `None` → `(-frame_x_radius, frame_x_radius)` | サンプリング区間（3番目の要素はステップ） |
| `color` | `ParsableManimColor` | `PURE_YELLOW` | 曲線の色 |
| `**kwargs` | — | — | `ParametricFunction` にそのまま渡される（`discontinuities`、`use_smoothing`…） |

#### サンプル: コサインとサインの比較

座標系は作成せず、2つの `FunctionGraph` を直接重ねます。青が `cos(3t)`、緑が `sin(3t)` で、位相がグリッド半セル分ずれているのがはっきり見えます。

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FunctionGraphDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("05-FunctionGraph", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        g1 = FunctionGraph(lambda t: np.cos(3 * t), x_range=[-4, 4], color=BLUE)   # コサイン曲線
        g2 = FunctionGraph(lambda t: np.sin(3 * t), x_range=[-4, 4], color=GREEN)   # サイン曲線
        lab = MathTex(r"\mathrm{FunctionGraph}(\cos 3t)\ \text{vs}\ \mathrm{FunctionGraph}(\sin 3t)",
                      font_size=32, color=GREY_B).to_edge(DOWN)   # メソッド要約ラベル
        win.play(Create(g1), run_time=1.6)   # コサイン曲線を描画
        win.play(Create(g2), run_time=1.6)   # サイン曲線を描画（グリッド半セル分ずれている）
        win.play(FadeIn(lab), run_time=0.9)   # 要約ラベルがフェードイン
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `FunctionGraph` は座標系を必要としません。`t` から `y` への関数を与えると線を描画します。`x_range=[-4, 4]` がサンプリング区間を制限します（指定しないと画面全体の幅が使われます）。2つの線は異なる色で順番に `Create` され、半セル分の位相差が一目で分かります。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-functiongraph.mp4" controls width="560"></video>

> 注意: `FunctionGraph` の `x_range` は**サンプリング区間**であり、データ座標ではありません（座標系についてはまったく関知しません）。目盛りとグリッドが必要な場合は代わりに `ax.plot` を使用してください。

## ParametricFunction（表のみ）

```python
def __init__(self, function: Callable[[float], Point3DLike], t_range: tuple = (0, 1),
             scaling: _ScaleBase = LinearBase(), dt: float = 1e-8,
             discontinuities: Iterable[float] | None = None, use_smoothing: bool = True,
             use_vectorized: bool = False, **kwargs) -> None:
```

パラメトリック曲線の基底クラスです: `function(t) -> (x, y, z)`。リサジュー図形などのパラメトリック曲線を単独で描画でき、`Axes.plot` が返すのもこのクラスです。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[float], Point3DLike]` | 必須 | `lambda t: (x(t), y(t), z(t))` |
| `t_range` | `tuple` | `(0, 1)` | `(t_min, t_max)` または `(t_min, t_max, step)`。ステップが省略された場合は `0.01` が補われる |
| `scaling` | `_ScaleBase` | `LinearBase()` | パラメータのスケーリング（対数軸は軸のスケーリングを自動的に継承する） |
| `dt` | `float` | `1e-8` | 不連続点の許容値 |
| `discontinuities` | `Iterable[float] \| None` | `None` | パラメータ t 上の不連続点 |
| `use_smoothing` | `bool` | `True` | スムージングするかどうか |
| `use_vectorized` | `bool` | `False` | t 配列全体を関数に渡すかどうか（出力形状 `[[x…],[y…],[z…]]`） |
| `**kwargs` | — | — | `VMobject` に渡される（`color`、`stroke_width`…） |

## CoordinateSystem.plot_parametric_curve

```python
def plot_parametric_curve(self, function: Callable[[float], np.ndarray],
                          use_vectorized: bool = False, **kwargs) -> ParametricFunction
```

座標系内にパラメトリック曲線を描画します。関数は**データ座標**を返し、内部で `c2p` が適用されます。カージオイドやリサジュー図形などのパラメトリック方程式に使用します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[float], np.ndarray]` | 必須 | `lambda t: np.array([x(t), y(t), 0])` |
| `use_vectorized` | `bool` | `False` | 関数がベクトル化をサポートしているかどうか |
| `**kwargs` | — | — | `ParametricFunction` に渡される。**`t_range` もここから渡される**（例: `t_range=[0, 2*PI]`） |

#### サンプル: パラメトリック方程式から `t_range` を使ってリサジュー曲線を描画

正方形に枠取られた座標系で、`np.array([sin(3t), sin(4t), 0])` がリサジュー曲線を描画します。`t_range=[0, TAU]` は `**kwargs` を通じて渡されます。

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, FunctionGraph, MathTex, Text, VGroup, np,
    YELLOW, RED, GREEN, BLUE, ORANGE, GREY_B, UP, DOWN, RIGHT, TAU,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ParametricCurveDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("05-parametric_curve", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        ax = Axes(x_range=[-2, 2, 1], y_range=[-2, 2, 1],
                  x_length=6, y_length=6)   # 正方形の枠取りにすることでリサジュー図形が歪まない
        curve = ax.plot_parametric_curve(   # "plot_parametric_curve": パラメトリック方程式から曲線を描画
            lambda t: np.array([np.sin(3 * t), np.sin(4 * t), 0]),   # x=sin(3t), y=sin(4t)
            t_range=[0, TAU], color=ORANGE)   # 引数 "t_range" は **kwargs を通じて渡される
        lab = VGroup(
            Text("plot_parametric_curve", font_size=24, color=GREY_B),
            MathTex(r"(\sin(3t),\, \sin(4t))", font_size=32, color=GREY_B),
        ).arrange(RIGHT, buff=0.06).to_edge(DOWN)   # パラメータ要約ラベル
        win.play(Create(ax), run_time=1.2)   # 座標系を描画
        win.play(Create(curve), run_time=2.3)   # リサジュー曲線を描画
        win.play(FadeIn(lab), run_time=0.9)   # 要約ラベルがフェードイン
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `x_length=y_length=6` と `[-2,2]²` の範囲を組み合わせることで、x と y の縮尺が等しくなり、リサジュー図形を歪めないための鍵になります。関数は**データ座標** `np.array([sin(3t), sin(4t), 0])` を返し、`plot_parametric_curve` が内部で `c2p` を適用します。`t_range=[0, TAU]` は `**kwargs` を通り、`ParametricFunction` に渡されます。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05-Function-Graphs-parametric.mp4" controls width="560"></video>

> 注意:
>
> - `plot_parametric_curve` の関数は**データ座標**（3要素の `np.array`）を返します。シーン座標を直接返す `ParametricFunction` とは異なります。
> - `t_range` を関数の引数に書かないでください。`**kwargs` を通じて渡してください。

---

関連: [2D座標系](02-二次元座標系-Axes.md) · [プロットラベルと補助線](05b-プロットラベルと補助線.md) · [導関数、原始関数、接線](05c-導関数-原始関数-接線.md) · [面積とリーマン矩形](06-面積とリーマン矩形.md)
