# グリッドと複素平面（NumberPlane / ComplexPlane）

`Axes` の上に背景グリッドを重ねると、最も一般的な「キャンバス」座標系が得られます。`NumberPlane` は方眼紙を提供し、`ComplexPlane` はその複素数版です（y 軸ラベルには `i` が付きます）。`c2p`/`n2p`/`plot`/`add_coordinates` はどちらでも機能します。パラメータについては [2D 座標系](02-二次元座標系-Axes.md) を参照してください。

## NumberPlane

```python
def __init__(self, x_range: Sequence[float] | None = None, y_range: Sequence[float] | None = None,
             x_length: float | None = None, y_length: float | None = None,
             background_line_style: dict | None = None, faded_line_style: dict | None = None,
             faded_line_ratio: int = 1, make_smooth_after_applying_functions: bool = True,
             **kwargs: Any) -> None:
```

デフォルトでは目盛り数字と矢印の先端は表示されません。軸ラベルは右下を向きます。`c2p`/`plot`/`add_coordinates` はすべて `Axes` から継承されます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x_range` / `y_range` | `Sequence[float] \| None` | `±frame_x_radius` / `±frame_y_radius`, step 1 | `Axes` と同じ。デフォルトでは**丸められていない**フレーム半径を使用します |
| `x_length` / `y_length` | `float \| None` | `None` | `None` ⇒ 1 データ単位 = 1 Manim 単位（グリッドが画面全体に広がる） |
| `background_line_style` | `dict \| None` | `{"stroke_color": BLUE_D, "stroke_width": 2, "stroke_opacity": 1}` | 主グリッド線のスタイル（`stroke_color`/`stroke_width`/`stroke_opacity` はすべて調整可能） |
| `faded_line_style` | `dict \| None` | メインスタイルの数値を半分にしたもの | 薄い小区分線のスタイル |
| `faded_line_ratio` | `int` | `1` | 小区分の密度: `2` → セルあたり 4 分割、`3` → 9 分割、`0` では薄い線を描画しません |
| `make_smooth_after_applying_functions` | `bool` | `True` | 現時点では効果はありません。デフォルトのままにしてください |
| `**kwargs` | — | — | `Axes` にそのまま渡されます（`axis_config`、`y_axis_config`、`tips`…） |

> **戻り値**: `NumberPlane` インスタンス。構築後、`background_lines` と `faded_lines`（どちらも `VGroup`）を個別に取り出せます。

#### サンプル: `background_line_style` / `faded_line_ratio` グリッドキャンバス

主グリッド線は半透明の太いティール線になり（`stroke_opacity=0.6`、`stroke_width=4`）、`faded_line_ratio=2` は各セルをさらに 2×2 の薄い線に分割するため、画面全体が均等に小区分された方眼紙になります。

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("04-NumberPlane", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        plane = NumberPlane(
            background_line_style={"stroke_color": TEAL, "stroke_width": 4, "stroke_opacity": 0.6},   # 引数 "background_line_style": 主グリッド線のスタイル
            faded_line_ratio=2,   # 引数 "faded_line_ratio": 各セルを 2x2 の薄い線に分割
        )
        lab = Text("faded_line_ratio=2  (each cell -> 4)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # 引数の要約ラベル
        win.play(Create(plane), run_time=2.0)   # 主グリッドと薄い小区分線を描画
        win.play(FadeIn(lab), run_time=0.8)   # 要約ラベルがフェードイン
        win.play(Wait(1.6))   # 1.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 範囲を渡さない `NumberPlane()` は「画面全体に広がるデフォルトの方眼紙」です。`background_line_style` は主グリッドの色・幅・不透明度のみを変更し、`faded_line_ratio` は各セルの小区分密度を制御します（`0` に設定すると主グリッドのみを描画します）。`Create` は主グリッドと薄い線をまとめて順番に描画します。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-numberplane.mp4" controls width="560"></video>

> 注意: `NumberPlane` はデフォルトで `x_length=None`（1 データ単位 = 1 Manim 単位）なので、`x_range` を変更するとグリッドの密度が直接変わります。画面上の比率を固定するには、`Axes` と同様に `x_length`/`y_length` を明示的に指定してください。

## ComplexPlane

```python
def __init__(self, **kwargs: Any) -> None:
```

複素数向けにカスタマイズされた `NumberPlane` です。y 軸ラベルには自動的に `i` が付き（`1i, 2i, -1i…`）、すべてのパラメータは `NumberPlane` から継承されます（`x_range`、`y_range`、`background_line_style`…）。

| メソッド | シグネチャ | 説明 |
| --- | --- | --- |
| `number_to_point` / `n2p` | `(number: float \| complex) -> np.ndarray` | `n2p(2 + 1j)` → シーン上の点。複素数が点を直接配置します |
| `point_to_number` / `p2n` | `(point) -> complex` | シーン上の点 → 複素数（`n2p` の逆） |
| `get_coordinate_labels` | `(*numbers, **kwargs) -> VGroup` | デフォルトでは x 軸に実数ラベル、y 軸に `1i, 2i…` を生成します |
| `add_coordinates` | `(*numbers, **kwargs) -> Self` | 座標ラベルを追加します。`[2, 1j, -3, -2j]` を渡してカスタマイズできます |

#### サンプル: `n2p` による複素数の配置と `get_vector` によるベクトル

青い複素平面上で、黄色い点は `n2p(2+1j)` で直接配置され、`MathTex` ラベルとペアになります。緑の矢印は `get_vector([1, -2])` で原点から `1-2i` まで伸びます。

```python
from real_time_manim import (
    Scene, NumberPlane, ComplexPlane, Dot, MathTex, Text,
    YELLOW, TEAL, BLUE_E, GREEN, GREY_B, UP, DOWN, UR,
    Create, FadeIn, GrowArrow, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ComplexPlaneDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("04-ComplexPlane", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        cplane = ComplexPlane(
            x_range=[-3, 3, 1], y_range=[-3, 3, 1],   # range/step パラメータは NumberPlane と同じ
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 2},   # グリッド線を青系に切り替える
        ).add_coordinates()   # y 軸ラベルには自動的に i が付く（1i, 2i…）
        d1 = Dot(cplane.n2p(2 + 1j), color=YELLOW)   # "n2p": 複素数 2+i をシーン上の点に直接変換
        label = MathTex("2+i").next_to(d1, UR, buff=0.2)   # 複素数ラベル
        vec = cplane.get_vector([1, -2], color=GREEN)   # "get_vector": 原点から (1,-2) への矢印
        lab = Text("n2p(2+1j) + get_vector([1,-2])",
                   font_size=24, color=GREY_B).to_edge(DOWN)   # メソッド要約ラベル
        win.play(Create(cplane), run_time=1.7)   # 複素平面を描画（i ラベルを含む）
        win.play(FadeIn(lab), run_time=0.8)   # 要約ラベルがフェードイン
        win.play(FadeIn(d1), Write(label), run_time=1.2)   # 黄色い点と "2+i" ラベルが登場
        win.play(GrowArrow(vec), run_time=1.2)   # 緑の矢印が原点から伸びる
        win.play(Wait(1.6))   # 1.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: `ComplexPlane` は複素数用の `NumberPlane` にすぎません。`add_coordinates()` の後、y 軸ラベルは `1i/2i` になります。`n2p(2+1j)` は複素数を直接シーン座標に変換して黄色い点を配置します。`get_vector([1, -2])` は原点から `1-2i` まで矢印を引きます（座標は x/y の順で渡します）。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/04-Grids-and-Complex-Plane-complexplane.mp4" controls width="560"></video>

> 注意:
>
> - `get_vector` は複素数ではなく **x/y の数値シーケンス** `[1, -2]` を受け取ります。複素数の場合は、まず `n2p` を呼び出してから手動で矢印を描画してください。
> - y 軸の `i` ラベルは `MathTex` を経由します。フォントは RTM/CE 組版エンジンに依存し、通常の違いです。

## NumberPlane.get_vector（表のみ）

```python
def get_vector(self, coords: Sequence[float], **kwargs) -> Arrow
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `coords` | シーケンス | 必須 | データ座標（x, y の順）。**原点**からその点までの `Arrow` を返します（`buff=0`） |
| `**kwargs` | — | — | `Arrow` に渡されます（`color`、`stroke_width`、`max_stroke_width_to_length_ratio`…） |

> **戻り値**: `Arrow`。サンプルは上記 ComplexPlane セクションを参照してください（`GrowArrow` で伸ばせます）。

## NumberPlane.prepare_for_nonlinear_transform（表のみ）

```python
def prepare_for_nonlinear_transform(self, num_inserted_curves: int = 50) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `num_inserted_curves` | `int` | `50` | 各パスに挿入されるベジエセグメントの最小数。`ApplyFunction` などの後の非線形アニメーションを滑らかにするために使います。変形アニメーションの前に一度呼び出してください |

---

関連: [2D 座標系](02-二次元座標系-Axes.md) · [座標変換](03-座標変換-c2p-p2c-add_coordinates.md) · [極座標と 3D 座標系](07-極座標と3D座標.md)
