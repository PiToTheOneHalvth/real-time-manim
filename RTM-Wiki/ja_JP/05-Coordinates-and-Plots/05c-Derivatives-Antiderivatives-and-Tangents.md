# 導関数、原始関数、接線

この節では、曲線上での座標変換と、微分積分の3点セットを扱います。

- `input_to_graph_point` / `input_to_graph_coords` は、x 値を曲線上のスクリーンポイント / データ座標に変換します。
- `plot_derivative_graph` は数値微分して `f'` を描画します。
- `plot_antiderivative_graph` は数値積分して `F` を描画します。
- `slope_of_tangent` / `angle_of_tangent` は、任意の点での接線の傾きと角度を返します。

陰関数曲線と割線グループについては、[プロットのラベルと補助線](05b-Plot-Labels-and-Helper-Lines.md)にあります。

> 注意: これらはすべて**数値的**手法です。導関数は有限差分、原始関数は台形公式を使い、記号的微分は行いません。`graph` 引数は `ax.plot` の戻り値である必要があります。メソッドは内部でそのサンプリング関数を読み取るためです。

## Axes.input_to_graph_point（エイリアス i2gp）

```python
def input_to_graph_point(
    self,
    x: float,
    graph: ParametricFunction | VMobject,
) -> Point3D:
```

曲線上の x における**スクリーンポイント**（シーン座標）を返します。`Dot` を配置したり距離を計算したりするのによく使われます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x` | `float` | 必須 | 入力 x 値 |
| `graph` | `ParametricFunction \| VMobject` | 必須 | `ax.plot` の戻り値 |

#### サンプル: `i2gp` / `i2gc` で曲線上の点を取る

グリッド付きの `NumberPlane` 上に `y=x²` を描画します。

- `input_to_graph_point(x=PI)` はスクリーンポイントを取得し、黄色いドットとラベルを配置します。
- `input_to_graph_coords(x=2.0)` はデータ座標を取得し、それを読み取って `(2.0, 4.0)` と表示します。

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TakePointDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("05c-input_to_graph", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = NumberPlane(x_range=[-2, 5, 1], y_range=[-1, 7, 1],   # グリッド付き座標系
                         background_line_style={"stroke_opacity": 0.4})   # グリッド線を薄くして主役を奪わないように
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # 放物線 y=x²
        lab = Text("i2gp(x) -> screen point   i2gc(x) -> data coords",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # メソッド概要ラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 座標系とラベルが一緒に入る
        win.play(Create(curve), run_time=0.8)   # 放物線を描画

        pos = ax.input_to_graph_point(x=PI, graph=curve)   # "input_to_graph_point"(エイリアス i2gp): x でのスクリーンポイント
        dot = Dot(pos, color=YELLOW)   # スクリーンポイントが手に入ったら、直接 Dot を配置
        tag = Text("i2gp(PI)", font_size=24, color=YELLOW).next_to(dot, UR, buff=0.2)
        win.play(FadeIn(dot), FadeIn(tag), run_time=0.4)   # 黄色いドットとラベルがフェードイン

        coords = ax.input_to_graph_coords(x=2.0, graph=curve)   # "input_to_graph_coords"(エイリアス i2gc): x でのデータ座標
        tag2 = Text("i2gc(2.0)=(%.1f, %.1f)" % coords,   # 読み取ったデータ座標を表示
                    font_size=24, color=GREEN).next_to(ax.c2p(2, 4), DR, buff=0.3)
        win.play(FadeIn(tag2), run_time=0.4)   # 読み取ったデータ座標がフェードイン
        win.play(Wait(0.6))   # 0.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作:

- `i2gp(PI)` は曲線上の点を直接「ピン留め」します。内部的には曲線の `PI` でのサンプリング値を取得し、`c2p` を通してスクリーン座標を得ます。戻り値は `Dot` や `next_to` に渡せます。
- `i2gc(2.0)` は逆方向で、スクリーンポイントを**データ座標** `(2, 4)` に変換します。サンプルでは `%.1f` で書式化し、点の横に表示して `2²=4` を確認します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-takepoint.mp4" controls width="560"></video>

> 注意: `i2gp` はシーン座標（直接 `Dot(pos)` に渡せます）を返し、`i2gc` はデータ座標（`(x, y)` のタプル）を返します。この2つを混同しないでください。

## Axes.input_to_graph_coords（エイリアス i2gc）

```python
def input_to_graph_coords(
    self, x: float, graph: ParametricFunction
) -> tuple[float, float]:
```

曲線上の x における**データ座標** `(x, y)`（スクリーンポイントではありません）を返し、曲線上の真の値を読み取るために使います。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x` | `float` | 必須 | 入力 x 値 |
| `graph` | `ParametricFunction` | 必須 | `ax.plot` の戻り値 |

## Axes.plot_derivative_graph

```python
def plot_derivative_graph(
    self,
    graph: ParametricFunction,
    color: ParsableManimColor = GREEN,
    **kwargs: Any,
) -> ParametricFunction:
```

曲線を数値微分し、元の曲線と同じフレーミングで導関数の曲線を返します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 必須 | 微分される曲線 |
| `color` | `ParsableManimColor` | `GREEN` | 導関数曲線の色 |
| `**kwargs` | — | — | `ParametricFunction` に渡されます |

#### サンプル: 導関数と原始関数の曲線

同じ座標系に3本の線が描画されます。

- 元の関数 `x²`（紫）
- 数値微分による `2x`（緑、原点を通る直線）
- 数値積分による原始関数 `x³/3`（オレンジ、台形公式で 0 から x まで積分、`y_intercept=0`）

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class DerivativeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("05c-derivative_antiderivative", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = Axes(x_range=[-1, 2.5, 1], y_range=[-2, 7, 1],
                  x_length=9, y_length=5.5)   # 3本の曲線を収めるフレーミング
        c1 = ax.plot(lambda x: x**2, color=PURPLE_B)   # 元の曲線 y=x²
        lab = Text("f=x^2   f'=2x   F=x^3/3 (y_intercept=0)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # メソッド概要ラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 座標系とラベルが一緒に入る
        win.play(Create(c1), run_time=0.7)   # 元の曲線を描画

        c2 = ax.plot_derivative_graph(c1, color=GREEN)   # "plot_derivative_graph": 数値微分で 2x を描画
        win.play(Create(c2), run_time=0.7)   # 導関数（原点を通る直線）を描画

        c3 = ax.plot_antiderivative_graph(c1, y_intercept=0,   # "plot_antiderivative_graph": 0 から x まで台形公式で積分
                                           color=ORANGE)   # 引数 "y_intercept": 積分定数（y 軸切片）
        win.play(Create(c3), run_time=0.9)   # 原始関数 x³/3 を描画
        win.play(Wait(0.6))   # 0.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作:

- `plot_derivative_graph(c1)` は `c1` のサンプル点上で中心差分 `(f(x+h)-f(x-h))/2h` を計算します。`x²` の導関数は原点を通る直線 `2x` に正確に一致します。
- `plot_antiderivative_graph(c1, y_intercept=0)` は 0 から各 x まで台形公式で積分します。`y_intercept` は積分定数で、`0.5` に変更するとオレンジの線全体が平行に 0.5 上へ移動します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-deriv.mp4" controls width="560"></video>

> 注意:
>
> - 導関数も原始関数も**数値的**な結果なので、曲線が急な箇所や不連続な箇所では誤差が生じます。
> - `plot_antiderivative_graph` の積分は常に最小の x から始まります。`y_intercept` はそれを垂直に移動させるだけです。

## Axes.plot_antiderivative_graph

```python
def plot_antiderivative_graph(
    self,
    graph: ParametricFunction,
    y_intercept: float = 0,
    samples: int = 50,
    use_vectorized: bool = False,
    **kwargs: Any,
) -> ParametricFunction:
```

曲線を台形公式で数値積分し、原始関数の曲線を返します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 必須 | 積分される曲線 |
| `y_intercept` | `float` | `0` | 積分定数（y 軸切片） |
| `samples` | `int` | `50` | 積分サンプル数。大きいほど精度は上がりますが、遅くなります |
| `use_vectorized` | `bool` | `False` | 関数が配列入力を受け付ける場合に `True` にすると高速化されます |
| `**kwargs` | — | — | `ParametricFunction` に渡されます |

## Axes.slope_of_tangent

```python
def slope_of_tangent(
    self, x: float, graph: ParametricFunction, **kwargs: Any
) -> float:
```

曲線上の x における接線の傾き（数値差分）を返します。そのまま `Line` に渡して接線を描画できます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x` | `float` | 必須 | 接点の x |
| `graph` | `ParametricFunction` | 必須 | 対象の曲線 |
| `**kwargs` | — | — | 内部の差分に渡されます（例: `dx`） |

#### サンプル: `slope_of_tangent` + `angle_of_tangent` による動的な接線

緩やかな放物線 `f=0.25x²+1` 上の x=-2/0/2 に3本の接線を描画します。

- `slope_of_tangent` が傾きを返し、半長 1.6 で両端点を外挿して緑の接線セグメントに結合します。
- `angle_of_tangent` の読み値（ラジアン）が、傾きとともに接点の横に表示されます。

```python
from real_time_manim import (
    Scene, Axes, NumberPlane, Dot, Line, Text, PI,
    YELLOW, PURPLE_B, GREEN, ORANGE, GREY_B, UP, DOWN, UR, DL, DR,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TangentDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("05c-slope_of_tangent", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = Axes(x_range=[-3, 3, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # 緩やかな放物線用のフレーミング
        f = lambda x: 0.25 * x**2 + 1   # 接線が急になりすぎないよう、より緩やかな放物線
        curve = ax.plot(f, color=PURPLE_B)   # 元の曲線
        lab = Text("slope_of_tangent(x) + angle_of_tangent(x)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # メソッド概要ラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 座標系とラベルが一緒に入る
        win.play(Create(curve), run_time=0.8)   # 曲線を描画

        for x0, side in ((-2, DL), (0, UP), (2, DR)):   # 3つの位置で接線を描画
            s = ax.slope_of_tangent(x=x0, graph=curve)   # "slope_of_tangent": 接線の傾き（数値）
            ang = ax.angle_of_tangent(x=x0, graph=curve)   # "angle_of_tangent": 接線と x 軸のなす角（ラジアン）
            p = ax.c2p(x0, f(x0))   # 接点
            half = 1.6   # 接線の長さの半分（データ単位）
            pa = ax.c2p(x0 - half, f(x0) + s * (-half))   # 傾きから両端点を外挿
            pb = ax.c2p(x0 + half, f(x0) + s * half)
            tline = Line(pa, pb, color=GREEN)   # 接線セグメント
            tag = Text("x=%+d  slope=%.1f  ang=%.2frad" % (x0, s, ang),   # 傾きと角度を併せて表示
                       font_size=20, color=GREY_B).next_to(p, side, buff=0.25)
            win.play(Create(tline), FadeIn(tag), run_time=0.5)   # 接線と読み出しが入る
        win.play(Wait(0.6))   # 0.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 接線セグメントは**手作業で構築**します。`slope_of_tangent` が傾き `s` を返した後、接点からデータ座標で `half=1.6` だけ左右に外挿し（`y = f(x0) + s·Δx`）、それを `c2p` でスクリーンポイントに変換して `Line` に結合します。`angle_of_tangent` はラジアン（`atan(s)`）を返し、傾きとともに読み出しテキストに埋め込まれます。

x=0 では傾きが 0 で接線は水平です。x=±2 では2本は対称で逆向きになります。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05c-Derivatives-Antiderivatives-and-Tangents-tangent.mp4" controls width="560"></video>

> 注意:
>
> - `slope_of_tangent` は**データ傾き**（dy/dx）を返します。データ座標の外挿に直接使うのは問題ありませんが、スクリーン傾きとしては使わないでください（x/y スケールが異なると歪みます）。
> - `angle_of_tangent` はラジアン単位です。

## Axes.angle_of_tangent

```python
def angle_of_tangent(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float = 1e-8,
) -> float:
```

曲線上の x における接線と x 軸との間の角度（ラジアン）、つまり `atan(slope_of_tangent(x))` を返します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x` | `float` | 必須 | 接点の x |
| `graph` | `ParametricFunction` | 必須 | 対象の曲線 |
| `dx` | `float` | `1e-8` | 差分ステップ |

---

関連: [関数グラフ](05-Function-Graphs.md) · [プロットのラベルと補助線](05b-Plot-Labels-and-Helper-Lines.md) · [面積とリーマン矩形](06-Areas-and-Riemann-Rectangles.md)