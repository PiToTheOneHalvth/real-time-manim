# 面積とリーマン矩形

このセクションでは、曲線下面積と積分近似を扱います。

- `get_area` は曲線から x 軸まで（または別の曲線まで）の塗りつぶし領域を生成します。
- `get_riemann_rectangles` はリーマン和の矩形グループ（左端 / 右端 / 中点サンプリング）を生成します。

接線と導関数については [導関数・原始関数・接線](05c-Derivatives-Antiderivatives-and-Tangents.md) を参照してください。

> 注意:
>
> - どちらのメソッドも `graph` に `ax.plot` の戻り値を渡す必要があります。内部的にそのサンプリング関数と `t_min` / `t_max` を読み取ります。
> - 面積の符号は自動的に処理されます。曲線が x 軸より下にある場合、`get_riemann_rectangles` は負の面積を示すために色を反転します。

## Axes.get_area

```python
def get_area(
    self,
    graph: ParametricFunction,
    x_range: tuple[float, float] | None = None,
    color: ParsableManimColor | Iterable[ParsableManimColor] = (BLUE, GREEN),
    opacity: float = 0.3,
    bounded_graph: ParametricFunction | None = None,
    **kwargs: Any,
) -> Polygon:
```

これは `Polygon` を返し、`x_range` 内の曲線下面積（または2つの曲線の間の面積）を表します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 必須 | 対象となる曲線 |
| `x_range` | `tuple[float, float] \| None` | `None` → 曲線の全範囲 | 面積の x 区間 |
| `color` | 単色 / 色シーケンス | `(BLUE, GREEN)` | リストを渡すと x 方向のグラデーションになります |
| `opacity` | `float` | `0.3` | 塗りの不透明度 |
| `bounded_graph` | `ParametricFunction \| None` | `None` | 上側の境界曲線。指定すると、面積は2つの曲線の**間**になります |
| `**kwargs` | — | — | `Polygon` に渡されます |

#### サンプル: `get_area` による曲線下面積

放物線 `0.5x²-0.5` 上で、2種類の面積を順番に示します。

- 最初に `[0,2]` から x 軸までの緑のグラデーション領域
- それを削除した後、直線 `y=3` を追加し、`bounded_graph` による2曲線間の面積を示します

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AreaDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成する
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインドする
        title = Text("06-get_area", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # 目盛り数値付きの座標系
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # 放物線
        lab = Text("get_area(x_range=(0,2)) + bounded_graph",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # パラメータ概要ラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 座標系とラベルが一緒に入る
        win.play(Create(quad), run_time=0.7)   # 放物線を描画する

        area = ax.get_area(quad, x_range=(0, 2),   # "get_area": 曲線の下から x 軸までの面積
                           color=(GREEN_B, GREEN_D), opacity=1)   # 引数 "color" / "opacity": 単色、グラデーションリスト、不透明度
        win.play(FadeIn(area), run_time=0.6)   # 緑のグラデーション領域がフェードインする
        win.play(FadeOut(area), run_time=0.3)   # 2曲線間デモのために削除する

        bound = ax.plot(lambda x: 3, color=RED)   # 2本目の曲線 y=3
        area2 = ax.get_area(quad, x_range=(-1.5, 1.5),   # "get_area" に "bounded_graph" を追加: 2つの曲線の間の面積
                            bounded_graph=bound, color=(BLUE_C, GREEN), opacity=0.6)
        win.play(Create(bound), run_time=0.4)   # 上側の境界線を描画する
        win.play(FadeIn(area2), run_time=0.6)   # 2つの線の間の面積がフェードインする
        win.play(Wait(0.6))   # 0.6 秒待つ
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作:

- 最初の `get_area` には `bounded_graph` を渡さないため、面積は曲線と x 軸の間になります。色リスト `color=(GREEN_B, GREEN_D)` を渡すと x 方向のグラデーションになり、`opacity=1` で不透明になります。
- 2番目では、まず上側の境界 `y=3` を描き、次に `bounded_graph=bound` によって積分領域が2つの曲線の間（下が曲線、上が直線）に切り替わります。`opacity=0.6` で少し透明感を残しています。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-area.mp4" controls width="560"></video>

> 注意:
>
> - `bounded_graph` は `graph` より**上**になければなりません。そうでないと面積が負になり、向きが反転します。
> - `get_area` は `Polygon` を返し、`FadeIn` / `Transform` アニメーションでラップできます。

## Axes.get_riemann_rectangles

```python
def get_riemann_rectangles(
    self,
    graph: ParametricFunction,
    x_range: Sequence[float] | None = None,
    dx: float = 0.1,
    input_sample_type: str = "left",
    stroke_width: float = 1,
    stroke_color: ParsableManimColor = BLACK,
    fill_opacity: float = 1,
    color: Iterable[ParsableManimColor] | ParsableManimColor = (BLUE, GREEN),
    show_signed_area: bool = True,
    bounded_graph: ParametricFunction | None = None,
    blend: bool = False,
    width_scale_factor: float = 1.001,
) -> VGroup:
```

リーマン和の矩形グループ（`VGroup`）を生成します。`dx` でセルに分割され、高さは `input_sample_type` に応じたサンプリングで設定されます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `graph` | `ParametricFunction` | 必須 | 近似対象の曲線 |
| `x_range` | `Sequence[float] \| None` | `None` → 曲線の全範囲 | 矩形を配置する区間 |
| `dx` | `float` | `0.1` | 矩形の幅（データ単位） |
| `input_sample_type` | `str` | `"left"` | サンプル点: `"left"`/`"right"`/`"center"` |
| `stroke_width` | `float` | `1` | 矩形のストローク幅 |
| `stroke_color` | `ParsableManimColor` | `BLACK` | ストローク色 |
| `fill_opacity` | `float` | `1` | 塗りの不透明度 |
| `color` | 色 / 色シーケンス | `(BLUE, GREEN)` | 単色、または位置に応じて補間されるグラデーション |
| `show_signed_area` | `bool` | `True` | 曲線が x 軸より下にあるときに負の面積を示すために色を反転する |
| `bounded_graph` | `ParametricFunction \| None` | `None` | 2つの曲線の間のリーマン矩形 |
| `blend` | `bool` | `False` | 隣接する矩形の色をブレンドするかどうか |
| `width_scale_factor` | `float` | `1.001` | 矩形幅の微調整係数（ストロークの継ぎ目を除去するため） |

#### サンプル: `get_riemann_rectangles` によるリーマン和近似

同じ放物線に対して2種類の矩形を描画します。

- `dx=0.25` の左端サンプリング（黄色。負の面積は自動的に色が反転）
- それらを削除した後、`dx=0.5` の中点サンプリング + `(BLUE, GREEN)` グラデーション

```python
from real_time_manim import (
    Scene, Axes, Text,
    YELLOW, BLUE, BLUE_C, RED, GREEN, GREEN_B, GREEN_D, GREY_B, UP, DOWN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RiemannDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成する
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインドする
        title = Text("06-get_riemann_rectangles", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き出す

        ax = Axes(x_range=[-3, 3, 1], y_range=[-2, 6, 1],
                  x_length=9, y_length=5.5).add_coordinates()   # 目盛り数値付きの座標系
        quad = ax.plot(lambda x: 0.5 * x**2 - 0.5, color=BLUE)   # 近似対象の放物線
        lab = Text("dx=0.25 left  ->  dx=0.5 center",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # パラメータ概要ラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   # 座標系とラベルが一緒に入る
        win.play(Create(quad), run_time=0.7)   # 放物線を描画する

        rects = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],   # "get_riemann_rectangles": リーマン和の矩形グループ
                                          dx=0.25,   # 引数 "dx": 矩形の幅
                                          input_sample_type="left",   # 引数 "input_sample_type": 左端サンプリング
                                          color=YELLOW)   # 引数 "color": 単色の塗り（負の面積は自動的に色が反転）
        win.play(FadeIn(rects), run_time=0.6)   # 左端の矩形がフェードインする
        win.play(FadeOut(rects), run_time=0.3)   # 削除して中点サンプリングに切り替える

        rects2 = ax.get_riemann_rectangles(quad, x_range=[-2.5, 2.5],
                                           dx=0.5,   # 幅が広いため矩形数は少なくなります
                                           input_sample_type="center",   # 中点サンプリング
                                           color=(BLUE, GREEN))   # 複数色リスト: グラデーションが自動的に作成される
        win.play(FadeIn(rects2), run_time=0.6)   # 中点 + グラデーション矩形がフェードインする
        win.play(Wait(0.6))   # 0.6 秒待つ
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作:

- `dx=0.25` は `[-2.5, 2.5]` 上に20個の矩形を作ります。左端サンプリングでは、高さは各小区間の**左端**での関数値になります。曲線が x 軸より下にある場所では高さが負になり、`show_signed_area=True` によって自動的に色が反転します（青緑）。
- 2番目のバージョンは `dx=0.5` で矩形数は半分になり、`input_sample_type="center"` は中点を取ります（より良い近似です）。`color=(BLUE, GREEN)` により、矩形の色が位置に応じて青から緑へ変化します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/06-Areas-and-Riemann-Rectangles-riemann.mp4" controls width="560"></video>

> 注意:
>
> - `dx` が小さいほど近似は良くなりますが、矩形が増えるため遅くなります。
> - `input_sample_type` は `"left"` / `"right"` / `"center"` と完全に記述する必要があります。省略形は受け付けられません。
> - 負の面積の反転は `show_signed_area` によって制御されます。

---

関連: [関数グラフ](05-Function-Graphs.md) · [プロットのラベルと補助線](05b-Plot-Labels-and-Helper-Lines.md) · [導関数・原始関数・接線](05c-Derivatives-Antiderivatives-and-Tangents.md)