# 数直線 NumberLine

`NumberLine` は目盛りの付いた直線で、`Axes` / `NumberPlane` / `BarChart` のすべての軸の基盤実装です。単体でもタイムラインとして、または数直線に沿って動く点のアニメーションに使用できます。このページではコンストラクタの引数を扱います。メソッド (`n2p`, `add_numbers`, `add_labels`, …) については [数直線メソッド](01b-数直線メソッド-変換-ラベル-目盛り.md) を参照してください。

## 引数

### クラス NumberLine

```python
def __init__(self, x_range: Sequence[float] | None = None, length: float | None = None,
             unit_size: float = 1, include_ticks: bool = True, tick_size: float = 0.1,
             numbers_with_elongated_ticks: Iterable[float] | None = None,
             longer_tick_multiple: int = 2, exclude_origin_tick: bool = False,
             rotation: float = 0, stroke_width: float = 2.0, include_tip: bool = False,
             tip_width: float = 0.35, tip_height: float = 0.35,
             tip_shape: type[ArrowTip] | None = None, include_numbers: bool = False,
             font_size: float = 36, label_direction: Point3DLike = DOWN,
             label_constructor: type = MathTex, scaling: _ScaleBase = LinearBase(),
             line_to_number_buff: float = 0.25, decimal_number_config: dict | None = None,
             numbers_to_exclude: Iterable[float] | None = None,
             numbers_to_include: Iterable[float] | None = None, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x_range` | `Sequence[float] \| None` | `None` → `[-7, 7, 1]` | `[x_min, x_max, x_step]`。2要素のタプルの場合は自動的に `step=1` が補われます。`step` は目盛り/数値ラベルの密度を設定します |
| `length` | `float \| None` | `None` | 数直線の全長（Manim単位）。指定すると `unit_size` を上書きし、逆算して設定します |
| `unit_size` | `float` | `1` | 隣接する整数目盛りの間隔。`length` が指定されていない場合に有効です |
| `include_ticks` | `bool` | `True` | 目盛りを描画するかどうか |
| `tick_size` | `float` | `0.1` | 目盛りの長さ |
| `numbers_with_elongated_ticks` | `Iterable[float] \| None` | `None` | 目盛りを長くする値。例: `[-2, 4]` |
| `longer_tick_multiple` | `int` | `2` | 長くした目盛りが通常の目盛りの何倍になるか |
| `exclude_origin_tick` | `bool` | `False` | 0 の目盛りを省略するかどうか（`Axes` の線形軸では既定で `True` に設定されます） |
| `rotation` | `float` | `0` | 数直線全体の回転角（ラジアン） |
| `stroke_width` | `float` | `2.0` | ストローク幅 |
| `include_tip` | `bool` | `False` | 端に矢印を追加するかどうか |
| `tip_width` | `float` | `0.35` | 矢印の幅 |
| `tip_height` | `float` | `0.35` | 矢印の高さ |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | 矢印の先端クラス（例: `StealthTip`）。`None` の場合は既定の先端を使用します |
| `include_numbers` | `bool` | `False` | `label_direction` の方向に数値ラベルを表示するかどうか |
| `font_size` | `float` | `36` | 数値/ラベルのフォントサイズ |
| `label_direction` | `Point3DLike` | `DOWN` | 数直線に対するラベルの方向 |
| `label_constructor` | `type` | `MathTex` | ラベルテキストのクラス (`MathTex`/`Tex`/`Text`…) |
| `scaling` | `_ScaleBase` | `LinearBase()` | 目盛りのスケーリングモード。対数目盛りにするには `LogBase()` を渡します（[目盛りとスケーリング](10-目盛りとスケーリング.md) を参照） |
| `line_to_number_buff` | `float` | `0.25` | ラベルと数直線の間の距離 |
| `decimal_number_config` | `dict \| None` | automatic | `DecimalNumber` に転送されます。既定では小数点以下の桁数は `step` から推測されます |
| `numbers_to_exclude` | `Iterable[float] \| None` | `None` | これらの値にはラベルを付けません |
| `numbers_to_include` | `Iterable[float] \| None` | `None` | これらの値のみにラベルを付けます（渡すと数値の追加がトリガーされ、`include_numbers=True` は不要です） |
| `**kwargs` | — | — | `Line` に転送されます（`color`、`stroke_opacity` など） |

> **戻り値**: `NumberLine` インスタンス (`VMobject`)。構築後によく使われる属性: `numbers`（数値グループ）、`labels`、`ticks`、`x_range`/`x_min`/`x_max`/`x_step`、`unit_size`、`scaling`。

> `x_range` に正と負の両方の値が含まれる場合、目盛りは 0 から数えます。また、必ずしも `min`/`max` に目盛りがあるとは限りません（`step` に依存します）。

#### サンプル: `x_range`/`length`/`include_tip`/`include_numbers` による基本的な構築

最もよく使われる4つの引数を一度に使います：データ範囲 `[-4,4]`、全長 `8`、矢印付き、数値付き。赤い点は `n2p` で軸に沿って移動します。

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class NumberLineBasicDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-NumberLine", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        line = NumberLine(x_range=[-4, 4, 1], length=8,   # 引数 "x_range": データ範囲とステップ; "length": 全長 8
                         include_numbers=True, include_tip=True)   # 引数 "include_numbers"/"include_tip": 数値ラベル + 端の矢印
        dot = Dot(line.n2p(2), color=RED)   # "n2p" を使って値 2 をシーン内の点に変換 (01b 参照)
        lab = Text("x_range=[-4,4,1]  length=8  tip+numbers",
                   font_size=26, color=GREY_B).next_to(line, DOWN, buff=0.6)   # 引数説明ラベル
        win.play(Create(line), run_time=1.5)   # 数直線全体を描画 (目盛り、数値、矢印)
        win.play(FadeIn(dot), FadeIn(lab), run_time=0.9)   # 赤い点とラベルがフェードイン
        win.play(dot.animate.move_to(line.n2p(-3)), run_time=1.7)   # 赤い点を軸に沿って値 -3 に移動
        win.play(dot.animate.move_to(line.n2p(3.5)), run_time=1.7)   # 次に値 3.5 へ (目盛りの間でも止まれる)
        win.play(Wait(1.6))   # 1.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず -4 から 4 まで、長さ 8 Manim 単位の数直線を描画します。`x_range` がデータ範囲と目盛りステップを設定し、`length` が画面上の長さを設定し、これらが合わさってスケールが決まります。`include_numbers=True` は自動的に数値を軸の下に配置し、`include_tip=True` は右端に矢印を追加します。

次に赤い点は `n2p(2)` によって値 2 の位置に置かれ、-3、3.5 へ順に移動します — `n2p` は「値 → シーン内の点」変換器です。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-basic.mp4" controls width="560"></video>

> 注意:
>
> - `length` を指定すれば `unit_size` の心配は不要です。逆算されて上書きされます。
> - 矢印は `x_max` の外側に描画されるため、赤い点やラベルをちょうど `x_max` 上に置かないでください。矢印と重なります。
> - 数直線の数値は既定で `MathTex` を使用します: **`real-time-manim[typst]` エクストラがインストールされ（かつ `RTM_TYPST=0` が設定されていない場合）、Typst バックエンドでコンパイルされます。それ以外の場合は本物の LaTeX です**。プレーンテキスト表示にするには `label_constructor=Text` を渡します。

### UnitInterval

```python
def __init__(self, unit_size: float = 10, numbers_with_elongated_ticks: list[float] | None = None,
             decimal_number_config: dict | None = None, **kwargs: Any) -> None:
```

`[0, 1]` 区間に特化した数直線です。`NumberLine` のサブクラスであり、そのすべてのメソッドを持ちます。既定のステップは 0.1 で小数点以下1桁、0 と 1 の目盛りは長く表示され、確率区間やベイズ図の構成要素となります。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `unit_size` | `float` | `10` | 単位長さ（通常の数直線よりも長く、フレームを埋めます） |
| `numbers_with_elongated_ticks` | `list[float] \| None` | `[0, 1]` | 長くする目盛りの位置 |
| `decimal_number_config` | `dict \| None` | `{"num_decimal_places": 1}` | 数値の書式 |
| `**kwargs` | — | — | `NumberLine` に転送されます（`x_range` なども転送され、上書きされます） |

> **戻り値**: `UnitInterval` インスタンス。

#### サンプル: `UnitInterval` の既定の外観

既定値がそのまま機能します。0〜1 が 10 単位を埋め、目盛りステップは 0.1、小数点以下1桁のラベル、両端の長い目盛り。

```python
from real_time_manim import (
    Scene, NumberLine, UnitInterval, Dot, Text, VGroup,
    YELLOW, RED, GREY_B, UP, DOWN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UnitIntervalDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-UnitInterval", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        line = UnitInterval(unit_size=10)   # 引数 "unit_size": 0~1 が 10 Manim 単位を埋める
        line.add_numbers()   # 0.1 ステップにより自動的に小数点以下1桁のラベルが付き、0/1 の目盛りは長く表示される
        lab = Text("UnitInterval(unit_size=10)", font_size=28,
                   color=GREY_B).next_to(line, DOWN, buff=0.6)   # 引数説明ラベル
        win.play(Create(line), run_time=1.5)   # [0,1] の数直線を描画
        win.play(FadeIn(lab), run_time=0.9)   # ラベルがフェードイン
        win.play(Wait(1.6))   # 1.6 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: `UnitInterval(unit_size=10)` は [0,1] 専用の数直線を描画し、`add_numbers()` は 0.1 ごとの目盛りの下に小数点以下1桁の数値を配置し、0 と 1 の目盛りは既定で長さが2倍に長くなります。手動で `NumberLine(x_range=[0,1,0.1], ...)` と書くのに比べ、「端の長い目盛り + 小数ラベル」の組み合わせが既定で設定されています。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/01-NumberLine-unitinterval.mp4" controls width="560"></video>

> 注意:
>
> - `UnitInterval` の `x_range` は `**kwargs` 経由で上書きできますが、上書きすると「単位区間」ではなくなるため、その場合は直接 `NumberLine` を使ったほうがよいでしょう。
> - 軸上の数値は `MathTex` を使用します (**`real-time-manim[typst]` エクストラがインストールされ、かつ `RTM_TYPST=0` が設定されていない場合は Typst バックエンドでコンパイルされ、それ以外の場合は本物の LaTeX です**)。CE の LaTeX 書体とのわずかな違いは正常です。

---

関連: [数直線メソッド](01b-数直線メソッド-変換-ラベル-目盛り.md) · [2次元座標系](02-二次元座標系-Axes.md) · [目盛りとスケーリング](10-目盛りとスケーリング.md)
