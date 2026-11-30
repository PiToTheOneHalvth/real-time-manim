# プロットラベルと補助線

このセクションでは、`ax.plot` で描いた曲線に注釈や補助を付ける方法を扱います。

- `plot_implicit_curve` は陰関数曲線 `f(x,y)=0` を描画します。
- `get_graph_label` / `get_T_label` は曲線上にラベルと三角形マーカーを配置します。
- `get_vertical_lines_to_graph` は x 軸から曲線まで垂直の破線を引きます。
- `get_secant_slope_group` は Δx / Δy / 割線のグループを構築します。

接線と導関数は [導関数・不定積分・接線](05c-Derivatives-Antiderivatives-and-Tangents.md) にあります。

> 注意: これらのメソッドはすべて `Axes`（および `NumberPlane` などのサブクラス）に属しているため、先に座標系が存在している必要があります。また、`graph` 引数は `ax.plot(...)` の戻り値である必要があります。メソッドは内部でそのサンプリング関数を読み取るためです。

## Axes.plot_implicit_curve

```python
def plot_implicit_curve(
    self,
    func: Callable[[float, float], float],
    min_depth: int = 5,
    max_quads: int = 1500,
    **kwargs: Any,
) -> ImplicitFunction:
```

これは `f(x, y) = 0` の等位曲線を求め、`ImplicitFunction` を返します。四分木がサンプリング領域を再帰的に分割し、`min_depth` は最小再帰深さ、`max_quads` は分割ブロックの最大数です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `func` | `Callable[[float, float], float]` | 必須 | 例: `lambda x, y: x**2 + y**2 - 4`。ゼロ等位曲線を求めるために使います |
| `min_depth` | `int` | `5` | 四分木の最小深さ。小さいほど高速ですが粗くなります |
| `max_quads` | `int` | `1500` | 分割ブロックの最大数。病的な関数が爆発するのを防ぎます |
| `**kwargs` | — | — | 曲線に渡されます（`color`、`stroke_width` など） |

#### サンプル: `plot_implicit_curve` で陰関数の円を描く

座標系のフレームは半径 2 に合わせてあり（`x_range=[-3,3]`、`y_range=[-2,2]`）、`x²+y²-4=0` の等位曲線が半径 2 の円になります。

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ImplicitDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン（self）をRTMウィンドウ（win）にバインド
        title = Text("05b-plot_implicit_curve", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 2, 1],
                  x_length=8, y_length=5)   # 範囲は半径 2 に合わせる
        circle = ax.plot_implicit_curve(lambda x, y: x**2 + y**2 - 4,   # "plot_implicit_curve": f(x,y)=0 の等位曲線
                                        color=TEAL)   # x²+y²=4、つまり半径 2 の円
        lab = Text("plot_implicit_curve(x^2+y^2-4=0)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # パラメータ概要ラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 座標系とラベルが一緒に入る
        win.play(Create(circle), run_time=1.2)   # 陰関数の円を描画
        win.play(Wait(0.6))   # 0.6 秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `plot_implicit_curve` は x 範囲を必要としません。フレーム領域の内側で `f(x,y)` に対して四分木分割を行い、符号が変わるブロックを `min_depth` まで半分に分割し、境界点を等位曲線につなぎます。フレーム（`x_range` / `y_range`）は曲線全体を囲める必要があり、そうでない場合は可視部分のみが描かれます。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-implicit.mp4" controls width="560"></video>

> 注意:
>
> - `plot_implicit_curve` は座標系のフレーム領域の内側だけを評価します。フレーム外の曲線部分は描かれません。
> - これは `ImplicitFunction` を返します。そのため、解析的な関数を必要とする `get_area` / `plot_derivative_graph` などのメソッドには **渡せません**。

## Axes.get_graph_label

```python
def get_graph_label(
    self,
    graph: ParametricFunction,
    label: float | str | VMobject = "f(x)",
    x_val: float | None = None,
    direction: Sequence[float] = RIGHT,
    buff: float = MED_SMALL_BUFF,
    color: ParsableManimColor | None = None,
    dot: bool = False,
    dot_config: dict[str, Any] | None = None,
) -> Mobject:
```

曲線上の指定された `x_val` の位置にラベルを配置します（既定では `MathTex` としてレンダリング）。同時に曲線上のドットを追加することもできます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 必須 | `ax.plot` の戻り値 |
| `label` | `float \| str \| VMobject` | `"f(x)"` | ラベルの内容（文字列は `MathTex` でレンダリングされます） |
| `x_val` | `float \| None` | `None` → 曲線の中点 | ラベルを置く x の位置 |
| `direction` | `Sequence[float]` | `RIGHT` | ドットに対するラベルの相対的な方向。例: `DL`（左下） |
| `buff` | `float` | `MED_SMALL_BUFF` | ラベルとドットの間隔 |
| `color` | `ParsableManimColor \| None` | `None` → 曲線の色 | ラベルの色 |
| `dot` | `bool` | `False` | 曲線上にドットも追加するかどうか |
| `dot_config` | `dict \| None` | `None` | ドットの設定（`radius`、`color` など） |

#### サンプル: `get_graph_label` + `get_T_label` による曲線ラベル

放物線 `y=x²` 上で 2 種類の注釈を示します。

- `get_graph_label(x_val=-2, direction=DL, dot=True)` は左下に「x²」ラベルを置き、ドットを追加します。
- `get_T_label(x_val=4, label="x-value")` は x=4 に三角形 + 垂直線 + テキストのマーカーグループを構築します。

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class LabelsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン（self）をRTMウィンドウ（win）にバインド
        title = Text("05b-graph_label_T_label", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = Axes(x_range=[-4, 4, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # 放物線用フレーム
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # 放物線 y=x²
        lab = Text("get_graph_label(x_val=-2) + get_T_label(x_val=4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # パラメータ概要ラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 座標系とラベルが一緒に入る
        win.play(Create(curve), run_time=0.8)   # 放物線を描画

        label = ax.get_graph_label(curve, "x^2", x_val=-2,   # "get_graph_label": 曲線上の x=-2 にラベルを置く
                                   direction=DL, dot=True)   # 引数 "dot": 曲線上のドットも追加
        win.play(FadeIn(label), run_time=0.5)   # ラベルとドットがフェードイン

        t_label = ax.get_T_label(x_val=4, graph=curve,   # "get_T_label": x=4 のマーカーグループ
                                 label="x-value")   # 三角形 + 垂直線 + テキストラベル
        win.play(FadeIn(t_label), run_time=0.5)   # T マーカーグループがフェードイン
        win.play(Wait(0.6))   # 0.6 秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: どちらの注釈も「先に構築し、後で再生する」方式です。

- `get_graph_label` は `MathTex("x^2")` でラベルを生成し、曲線上の x=-2 の点に `next_to` で配置します。`direction=DL` は配置方向を指定し、`dot=True` は曲線上のドットも固定します。
- `get_T_label` は `VGroup`（三角形 + x 軸から曲線まで引いた垂直線 + テキスト）を返し、1 回の `FadeIn` でグループ全体を画面に表示します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-labels.mp4" controls width="560"></video>

> 注意:
>
> - `get_graph_label` の `label` は `MathTex` を通ります（既定は通常の LaTeX。`real-time-manim[typst]` エクストラがインストールされ、`RTM_TYPST=0` が設定されていない場合は Typst バックエンドでコンパイルされます）。そのため `x²` ではなく `x^2` と書いてください。
> - `get_T_label` の三角形は x 軸上に、テキストは線の横に配置されます。それぞれの `color` は別々で、`triangle_color` / `label_color` で制御します。

## Axes.get_T_label

```python
def get_T_label(
    self,
    x_val: float,
    graph: ParametricFunction,
    label: float | str | Mobject | None = None,
    label_color: ParsableManimColor | None = None,
    triangle_size: float = MED_SMALL_BUFF,
    triangle_color: ParsableManimColor | None = WHITE,
    line_func: type[Line] = Line,
    line_color: ParsableManimColor = PURE_YELLOW,
) -> VGroup:
```

x 軸上の三角形 + 垂直線 + テキストラベルからなるマーカーグループ全体を構築します。x 値に対応する曲線上の点を示すためによく使われます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x_val` | `float` | 必須 | マーカーを置く x |
| `graph` | `ParametricFunction` | 必須 | 垂直線を引き上げる対象の曲線 |
| `label` | `float \| str \| Mobject \| None` | `None` → テキストなし | テキストラベル（文字列は `MathTex` を通ります） |
| `label_color` | `ParsableManimColor \| None` | `None` | テキストの色 |
| `triangle_size` | `float` | `MED_SMALL_BUFF` | 三角形のサイズ |
| `triangle_color` | `ParsableManimColor \| None` | `WHITE` | 三角形の色 |
| `line_func` | `type[Line]` | `Line` | 垂直線の種類。`DashedLine` に切り替え可能 |
| `line_color` | `ParsableManimColor` | `PURE_YELLOW` | 垂直線の色 |

## Axes.get_secant_slope_group

```python
def get_secant_slope_group(
    self,
    x: float,
    graph: ParametricFunction,
    dx: float | None = None,
    dx_line_color: ParsableManimColor = PURE_YELLOW,
    dy_line_color: ParsableManimColor | None = None,
    dx_label: float | str | None = None,
    dy_label: float | str | None = None,
    include_secant_line: bool = True,
    secant_line_color: ParsableManimColor = GREEN,
    secant_line_length: float = 10,
) -> VGroup:
```

`(x, f(x))` の位置に、Δx の水平線分 + Δy の垂直線分 + 任意のテキストラベル + 割線からなるグループを構築します。「割線の傾き = Δy/Δx」を説明するときにそのまま使えます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x` | `float` | 必須 | 割線の開始 x |
| `graph` | `ParametricFunction` | 必須 | 対象の曲線 |
| `dx` | `float \| None` | `None` → x 軸の長さの 10% | 水平方向の増分 |
| `dx_line_color` | `ParsableManimColor` | `PURE_YELLOW` | Δx 線分の色 |
| `dy_line_color` | `ParsableManimColor \| None` | `None` → `dx` と同じ | Δy 線分の色 |
| `dx_label` / `dy_label` | `float \| str \| None` | `None` | 線分の横に置くテキストラベル |
| `include_secant_line` | `bool` | `True` | 割線自体を含めるかどうか |
| `secant_line_color` | `ParsableManimColor` | `GREEN` | 割線の色 |
| `secant_line_length` | `float` | `10` | 割線の長さ（シーン単位） |

#### サンプル: `get_vertical_lines_to_graph` + 割線グループ

まず `get_vertical_lines_to_graph(x_range=[0,4], num_lines=9)` が、サンプリング位置を示すために 9 本の等間隔のグレーの垂直破線を曲線まで引き上げます。次に `FadeOut` がそれらを削除し、最後に x=2 で Δx=1 の割線グループを構築します。

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, TEAL, PURPLE_B, GREEN, GREY, GREY_B, UP, DOWN, DL,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SecantDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン（self）をRTMウィンドウ（win）にバインド
        title = Text("05b-secant_slope_group", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = Axes(x_range=[-1, 5, 1], y_range=[-1, 7, 1],
                  x_length=9, y_length=5.5)   # 放物線用フレーム
        curve = ax.plot(lambda x: x**2, color=PURPLE_B)   # 放物線 y=x²
        lab = Text("get_vertical_lines_to_graph(9) + secant(dx=1)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # パラメータ概要ラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 座標系とラベルが一緒に入る
        win.play(Create(curve), run_time=0.8)   # 放物線を描画

        vlines = ax.get_vertical_lines_to_graph(curve, x_range=[0, 4],   # "get_vertical_lines_to_graph": 垂直破線を等間隔で曲線まで引き上げる
                                                num_lines=9, color=GREY)   # 引数 "num_lines": 破線の本数
        win.play(Create(vlines), run_time=0.6)   # 垂直破線グループを描画
        win.play(FadeOut(vlines), run_time=0.3)   # 割線グループのためのスペースを空けるため破線を削除

        group = ax.get_secant_slope_group(x=2.0, graph=curve, dx=1.0,   # "get_secant_slope_group": Δx 水平線 + Δy 垂直線 + 割線を 1 つのグループとして作成
                                          dx_label="dx", dy_label="dy",   # 引数 "dx_label" / "dy_label": 線の横のラベル
                                          secant_line_color=GREEN, secant_line_length=4)   # 引数 "secant_line_color" / "secant_line_length": 割線のスタイル
        win.play(FadeIn(group), run_time=0.8)   # 割線グループがフェードイン
        win.play(Wait(0.6))   # 0.6 秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作:

- `get_vertical_lines_to_graph` は `x_range=[0,4]` 内に等間隔で `num_lines=9` 本の線を配置し、それぞれを x 軸から曲線まで垂直に引き上げます（`**kwargs` に `color=GREY` などのスタイルを渡します）。
- `get_secant_slope_group(x=2.0, dx=1.0)` は `VGroup`（水平線分 [2,3]、垂直線分 [f(2),f(3)]、「dx」「dy」テキスト、緑の割線）を構築し、`FadeIn` でグループ全体を画面に表示します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/05b-Plot-Labels-and-Helper-Lines-secant.mp4" controls width="560"></video>

> 注意:
>
> - `get_secant_slope_group` の `secant_line_length` はデータ単位ではなく**シーン単位**です。画面からはみ出さないように小さめの値（例: 4）を指定してください。
> - `dx_label` / `dy_label` は `MathTex` を通ります。

## Axes.get_vertical_lines_to_graph

```python
def get_vertical_lines_to_graph(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    num_lines: int = 20,
    **kwargs: Any,
) -> VGroup:
```

x 軸から曲線まで垂直の破線を等間隔に引き、サンプリング位置を示します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 必須 | 対象の曲線 |
| `x_range` | `Sequence[float] \| None` | `None` → 曲線の全範囲 | 線分を配置する区間 `[x_min, x_max]` |
| `num_lines` | `int` | `20` | 線の本数 |
| `**kwargs` | — | — | 各 `DashedLine` に渡されます（`color`、`stroke_width` など） |

---

関連: [関数グラフ](05-Function-Graphs.md) · [導関数・不定積分・接線](05c-Derivatives-Antiderivatives-and-Tangents.md) · [面積とリーマン矩形](06-Areas-and-Riemann-Rectangles.md)