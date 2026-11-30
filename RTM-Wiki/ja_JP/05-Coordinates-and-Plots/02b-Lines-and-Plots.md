# ガイド線と折れ線グラフ

`Axes` のメソッドで、「グラフを読む」注釈と「離散データ折れ線グラフ」のためのもの: 曲線/点への水平・垂直ガイド線の追加 (`get_vertical_line` など) と、離散データ点からの折れ線グラフの描画 (`plot_line_graph`)。

## メソッド

### get_vertical_line / get_horizontal_line / get_lines_to_point

```python
def get_vertical_line(self, point: Point3DLike, **kwargs) -> Line
def get_horizontal_line(self, point: Point3DLike, **kwargs) -> Line
def get_lines_to_point(self, point: Point3DLike, **kwargs) -> VGroup
```

x 軸 / y 軸からシーン上の点までガイド線を描画します (既定では `DashedLine`)。「グラフを読む」際の最も一般的な注釈です。`get_lines_to_point` は水平線と垂直線を一度に返します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `point` | `Point3DLike` | 必須 | 目標点 (通常は `ax.c2p(...)` から取得) |
| `**kwargs` | — | — | `get_line_from_axis_to_point` に転送されます: `line_func` (例: `Line`)、`line_config` (例: `{"dashed_ratio": 0.85}`)、`color`、`stroke_width` |

> **戻り値**: `Line` / `VGroup` (`play` に渡すか、シーンに `add` します)。

### get_line_from_axis_to_point

```python
def get_line_from_axis_to_point(self, index: int, point: Point3DLike, line_func: type[Line] = DashedLine,
                                line_config: dict | None = None, color: ParsableManimColor | None = None,
                                stroke_width: float = 2) -> Line
```

上記2つのメソッドの背後にある汎用版です。軸番号 `index` から `point` まで、カスタマイズ可能な線クラスで線を描画します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `index` | `int` | 必須 | `0`=x軸、`1`=y軸 |
| `point` | `Point3DLike` | 必須 | 目標点 |
| `line_func` | `type[Line]` | `DashedLine` | 線クラス。例: `Line`、`Arrow` |
| `line_config` | `dict \| None` | `None` | `line_func` に渡されるパラメータ |
| `color` | `ParsableManimColor \| None` | mobject の既定色 | 線の色 |
| `stroke_width` | `float` | `2` | ストローク幅 |

> **戻り値**: `Line`。

#### サンプル: 垂直破線 / 両方の線 / 選んだ線クラスによる汎用版

同じ座標系に3種類のガイド線を次々に描画します。x軸から点までの青い垂直破線、水平線と垂直線の灰色のペア、y軸から点までの緑の**実線** (`line_func=Line` を使った汎用版) です。

```python
from real_time_manim import Scene, Axes, Dot, Line, Text, \
    YELLOW, RED, BLUE, GREEN, GREY, GREY_B, UP, DOWN, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class GuideLinesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("02b-guide-lines", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = Axes(x_range=[-4, 4, 1], y_range=[-3, 3, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # 目盛り数字付きの座標系
        p = ax.c2p(2, 1.5)   # 目標点: データ座標 (2, 1.5)
        dot = Dot(p, color=RED)   # 目標点のドット
        vline = ax.get_vertical_line(p, color=BLUE)   # "get_vertical_line": x 軸から点までの垂直破線
        both = ax.get_lines_to_point(ax.c2p(-3, -1), color=GREY)   # "get_lines_to_point": 水平ガイド線と垂直ガイド線の両方
        solid = ax.get_line_from_axis_to_point(   # "get_line_from_axis_to_point": 選んだ線クラスによる汎用版
            1, ax.c2p(3, -2), line_func=Line, color=GREEN)   # y 軸 (index=1) から点まで実線を引く
        lab = Text("vertical / lines_to_point / from_axis(1, Line)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # メソッド説明ラベル
        win.play(Create(ax), run_time=0.8)   # 座標系を描画
        win.play(FadeIn(lab), run_time=0.3)   # 説明ラベルがフェードイン
        win.play(FadeIn(dot), run_time=0.3)   # 目標点がフェードイン
        win.play(Create(vline), run_time=0.6)   # 青い垂直破線が x 軸から点まで伸びる
        win.play(Create(both), run_time=0.6)   # 灰色の水平・垂直ガイド線
        win.play(Create(solid), run_time=0.6)   # 緑の実線が y 軸から点までつながる
        win.play(Wait(0.6))   # 0.6 秒待つ
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 赤いドットがデータ座標 (2, 1.5) に固定され、`get_vertical_line` は **x 軸**から上へ破線を引きます。`get_lines_to_point` は (-3, -1) に水平線と垂直線を一度に与えます。最後に汎用版 `get_line_from_axis_to_point(1, ...)` は **y 軸** (`index=1`) から (3, -2) まで**実線** (`line_func=Line`) を引きます。3つのメソッドの生成物はすべて通常の `Line` ファミリーのオブジェクトなので、`Create` で直接描画できます。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-lines.mp4" controls width="560"></video>

> 注意:
>
> - ガイド線の基準点は**シーン上の点**であり、データ座標ではありません。先に `ax.c2p(...)` を呼び出してから渡してください。
> - `get_vertical_line` は常に x 軸から始まります。y 軸から始めるには、`index=1` を指定した汎用版を使用してください。

### plot_line_graph

```python
def plot_line_graph(self, x_values: Iterable[float], y_values: Iterable[float],
                    z_values: Iterable[float] | None = None, line_color: ParsableManimColor = PURE_YELLOW,
                    add_vertex_dots: bool = True, vertex_dot_radius: float = 0.08,
                    vertex_dot_style: dict | None = None, **kwargs) -> VDict
```

**離散データ点**から折れ線グラフを描画します (関数のサンプリングではありません)。各点は `c2p` で変換され、直線セグメントで結ばれます。既定では各頂点に `Dot` が配置されます。`VDict` を返し、折れ線は `line_graph["line_graph"]`、ドットは `line_graph["vertex_dots"]` です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x_values` | `Iterable[float]` | 必須 | x データ |
| `y_values` | `Iterable[float]` | 必須 | y データ (x と同じ長さであること) |
| `z_values` | `Iterable[float] \| None` | `None` (すべて 0) | 3D データ |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | 折れ線の色 |
| `add_vertex_dots` | `bool` | `True` | 頂点ドットを描画するかどうか |
| `vertex_dot_radius` | `float` | `0.08` | ドットの半径 |
| `vertex_dot_style` | `dict \| None` | `None` | `Dot` に渡されるスタイル |
| `**kwargs` | — | — | 折れ線 `VGroup` に渡されます (例: `stroke_width=4`) |

> **戻り値**: `VDict` (キー `"line_graph"` が折れ線、`"vertex_dots"` がドット)。

#### サンプル: `plot_line_graph` による離散折れ線グラフ

4つの離散データ点を金色の折れ線 (ストローク幅 4) で結び、その後に頂点ドットをフェードインさせます。2つのセグメントの間の「角」はデータ点そのものです。

```python
from real_time_manim import Scene, Axes, Text, \
    YELLOW, GREY_B, UP, DOWN, GOLD_E, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class LineGraphDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("02b-plot_line_graph", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1],
                  x_length=8, y_length=5).add_coordinates()   # 第1象限の座標系
        lg = ax.plot_line_graph(x_values=[0, 1.5, 2.8, 4],   # "plot_line_graph": 離散データ点を結ぶ (関数のサンプリングではない)
                                y_values=[1, 3, 4, 2.5],
                                line_color=GOLD_E, stroke_width=4)   # 引数 "line_color"/"stroke_width": 折れ線の色とストローク幅
        lab = Text("plot_line_graph(x=[0,1.5,2.8,4], y=[1,3,4,2.5])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 引数説明ラベル
        win.play(Create(ax), run_time=0.7)   # 座標系を描画
        win.play(FadeIn(lab), run_time=0.3)   # 説明ラベルがフェードイン
        win.play(Create(lg["line_graph"]), run_time=1.0)   # 折れ線自体 (返された VDict の "line_graph" キー)
        win.play(FadeIn(lg["vertex_dots"]), run_time=0.5)   # 頂点ドット ("vertex_dots" キー)
        win.play(Wait(0.6))   # 0.6 秒待つ
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: `plot_line_graph` は4つのデータ点 `(0,1) (1.5,3) (2.8,4) (4,2.5)` を受け取り、それぞれを `c2p` で変換して直線セグメントで結びます。つまり**離散折れ線**を描画し、点と点の間の補間は行わないため、「角」はデータ点そのものです。戻り値は `VDict` で、折れ線は `lg["line_graph"]`、頂点ドットは `lg["vertex_dots"]` から取得でき、2つを別々にアニメーションできます (サンプルでは最初に線を描き、その後でドットを点灯させています)。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/02b-Lines-and-Plots-linegraph.mp4" controls width="560"></video>

> 注意: `x_values`/`y_values` は同じ長さである必要があります (内部では `zip(strict=True)` で、長さが一致しない場合は `ValueError` が発生します)。滑らかな曲線には代わりに [`ax.plot`](05-Function-Graphs.md) を使用してください。

---

関連: [2次元座標系](02-Axes.md) · [座標変換](03-Coordinate-Conversion.md) · [プロットラベルと補助線](05b-Plot-Labels-and-Helper-Lines.md)