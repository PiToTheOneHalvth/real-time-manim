# 線と矢印 (1): 線分、破線、矢印

「線」と「矢印」は2種類の基本的な構成要素です。`Line` ファミリー (直線、曲線、破線、接線、直角エルボー) と `Arrow` ファミリー (片方向/双方向矢印、ベクトル)。これらのクラスはすべて `mobject/geometry/line.py` で定義されており、塗りとストロークのスタイル (参照: [VMobject スタイル](07-VMobject-Styles.md)) を受け取ります。矢印は先端形状を変更することもできます (参照: [矢印の先端](02b-Arrow-Tips.md))。

レンダリングパスについて:

- `Line` / `DashedLine` / `Arrow` はネイティブパスを使用 (コアクラスは 2026-10-11 にレンダリング検証済み);
- `TangentLine` (`line.py:413`、`Line` サブクラス) はネイティブ `_send_line` (`paint.py:996`) を使用;
- `Vector` / `DoubleArrow` (`line.py:714/819`、`Arrow` サブクラス) はネイティブ `_send_arrow` (`paint.py:967`; `DoubleArrow` には専用の `tests/test_double_arrow.py` もあります);
- 唯一 `Elbow` (`line.py:465`、直接の `VMobject` 子孫) は汎用フォールバックに落ちます。

4つすべてが2つのサンプルでレンダリング・検証済みです。

## 引数

### Line, DashedLine, TangentLine (`02-Lines-and-Arrows-lines.mp4` 内), Elbow (`02-Lines-and-Arrows-lines.mp4` 内、汎用フォールバック)

```python
def __init__(self, start: Point3DLike | Mobject = [-1, 0, 0],
             end: Point3DLike | Mobject = [1, 0, 0], buff: float = 0,
             path_arc: float = 0, **kwargs: Any) -> None:  # Line

def __init__(self, *args: Any, dash_length: float = 0.05,
             dashed_ratio: float = 0.5, **kwargs: Any) -> None:  # DashedLine

def __init__(self, vmob: VMobject, alpha: float, length: float = 1,
             d_alpha: float = 1e-06, **kwargs: Any) -> None:  # TangentLine

def __init__(self, width: float = 0.2, angle: float = 0,
             **kwargs: Any) -> None:  # Elbow
```

線分と破線 (`DashedLine` の位置引数は `Line` と同じ):

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `start` / `end` | `Point3DLike \| Mobject` | `[-1,0,0]` / `[1,0,0]` | 始点 / 終点; **座標**と `Mobject` を受け取ります (`Mobject` の場合、線は自動的にオブジェクトに取り付けられます) |
| `buff` | `float` | `0` | 両端の内側への余白 |
| `path_arc` | `float` | `0` | 線分を円弧に曲げる角度 (ラジアン); `0` は直線、符号は曲がる方向を制御します |
| `dash_length` | `float` | `0.05` | (`DashedLine`) 各実線ダッシュの長さ |
| `dashed_ratio` | `float` | `0.5` | (`DashedLine`) 「ダッシュ+間隔」周期のうちの**実線部分の割合**: `0.5` でダッシュと間隔が等しくなり、1に近いほど連続的に見えます |

> **Line / DashedLine の戻り値**: 線オブジェクト (`Line` は `VMobject` を継承)。0.21 以降 `DashedLine` は上記の2つのダッシュパラメータのみです — `num_dashes=` はありません (古い参照をコピーしないでください。`**kwargs` に飲み込まれるかエラーになります)。

接線と直角:

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | 必須 | (`TangentLine`) 接線を取る曲線 (任意の `VMobject` が動作) |
| `alpha` | `float` | 必須 | (`TangentLine`) 曲線上の位置比率; `0` は始点、`1` は終点、中点は `0.5` |
| `length` | `float` | `1` | (`TangentLine`) 接線セグメントの全長 |
| `d_alpha` | `float` | `1e-06` | (`TangentLine`) 数値微分のステップ; **変更しないでください** |
| `width` | `float` | `0.2` | (`Elbow`) 2つの短いセグメントの長さ |
| `angle` | `float` | `0` | (`Elbow`) 全体の回転 (ラジアン); `PI/2` は90°回転して向きを変えます |

> **TangentLine / Elbow の戻り値**: 直線セグメントオブジェクト。

#### サンプル: 直線、曲線、破線、接線、直角

左列には上から順に4本の線があります: デフォルトの直線、同じ端点から `path_arc=0.6` で曲げた円弧、`dash_length=0.15` のシアン色の破線。右上には円弧がありその中点に赤い接線が付いています。右下には `angle=0` と `angle=PI/2` の2つの `Elbow` が描かれています。

```python
from real_time_manim import Scene, Line, DashedLine, TangentLine, Elbow, Arc, Text, \
    BLUE, YELLOW, ORANGE, TEAL, GREEN, RED, GREY_B, UP, DOWN, PI, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class LinesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン「self」をRTMウィンドウ「win」にバインド
        title = Text("02-Line / DashedLine / TangentLine / Elbow", font_size=28, color=YELLOW)
        title.to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— Line: 始点と終点 + path_arcが「直線」を曲げる ——
        ln = Line([-5.6, 2.2, 0], [0.4, 2.2, 0], stroke_width=6, color=YELLOW)   # path_arc=0のデフォルト: 直線
        c1 = Text("Line(start, end)", font_size=22, color=GREY_B).next_to(ln, DOWN, buff=0.15)
        win.play(Create(ln), FadeIn(c1), run_time=0.6)   # 直線+キャプションを描画

        ln2 = Line([-5.6, 0.9, 0], [0.4, 0.9, 0], path_arc=0.6, stroke_width=6, color=ORANGE)   # 同じ端点、path_arc≠0で円弧に曲がる
        c2 = Text("Line(path_arc=0.6)", font_size=22, color=GREY_B).next_to(ln2, DOWN, buff=0.15)
        win.play(Create(ln2), FadeIn(c2), run_time=0.6)   # 円弧+キャプションを描画

        # —— DashedLine: dash_length / dashed_ratio ——
        dl = DashedLine([-5.6, -0.7, 0], [0.4, -0.7, 0], dash_length=0.15,
                       dashed_ratio=0.55, color=TEAL, stroke_width=5)   # ダッシュ0.15、実線割合0.55
        c3 = Text("DashedLine(dash_length=0.15)", font_size=22, color=GREY_B).next_to(dl, DOWN, buff=0.15)
        win.play(Create(dl), FadeIn(c3), run_time=0.6)   # 破線+キャプションを描画

        # —— TangentLine: alphaにおける曲線の接線 ——
        arc = Arc(radius=1.0, start_angle=-PI / 3, angle=2 * PI / 3, color=BLUE, stroke_width=6)
        arc.shift([4.6, 1.9, 0])   # 右上に円弧を配置
        tl = TangentLine(arc, 0.5, length=2.4, color=RED, stroke_width=6)   # 円弧の中点(alpha=0.5)での接線
        c4 = Text("TangentLine(arc, 0.5)", font_size=22, color=GREY_B).move_to([4.6, 0.3, 0])   # 接線の下
        win.play(Create(arc), run_time=0.5)   # まず円弧を描画
        win.play(Create(tl), FadeIn(c4), run_time=0.6)   # 次に接線+キャプション

        # —— Elbow: 直角コーナー (angleが向きを変える) ——
        e1 = Elbow(width=0.5, angle=0, color=GREEN, stroke_width=6).shift([3.8, -1.9, 0])   # 元の向き
        e2 = Elbow(width=0.5, angle=PI / 2, color=GREEN, stroke_width=6).shift([5.4, -1.9, 0])   # 90°回転
        c5 = Text("Elbow(angle=0 / PI/2)", font_size=22, color=GREY_B).move_to([4.6, -2.9, 0])
        win.play(FadeIn(e1), FadeIn(e2), run_time=0.5)   # 両方のコーナーが同時に出現
        win.play(FadeIn(c5), run_time=0.3)   # キャプションをフェードイン
        win.play(Wait(0.6))   # 0.6秒ポーズ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: フレームは3つのブロックに分かれています。

- 左列の3本の線は同じ端点ペアを共有しています: 1本目はデフォルト (黄色の直線)、2本目は `path_arc=0.6` を追加してオレンジ色の円弧に曲がり、3本目は `DashedLine` で `dash_length=0.15` のシアン色の破線を引きます。
- 右上にはまず青い円弧が描かれ、次にその中点 (`alpha=0.5`) に長さ2.4の赤い接線が生成されます。
- 右下では、元の向きと90°回転した2つの直角エルボーが `angle` の効果を直接対比します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-lines.mp4" controls width="560"></video>

> 注意:
>
> - `start` / `end` に `Mobject` を与えると、線はそのオブジェクトに取り付けられます (「コネクタ線」で非常に一般的です)。
> - `path_arc` の曲がる方向は符号で決まります — 正と負で反対側に曲がります。
> - `TangentLine` の `alpha` は**曲線パラメータ比率**であり、x座標ではありません — 曲線が大きく蛇行する場合、「中点」は必ずしも幾何学的中点ではありません。
> - `Elbow` のデフォルト長は0.2のみで、小さなコーナーマークであり、座標軸ではありません。

### Arrow, Vector (`02-Lines-and-Arrows-arrows.mp4` 内), DoubleArrow (`02-Lines-and-Arrows-arrows.mp4` 内、専用 `tests/test_double_arrow.py`)

```python
def __init__(self, *args: Any, stroke_width: float = 6, buff: float = 0.25,
             max_tip_length_to_length_ratio: float = 0.25,
             max_stroke_width_to_length_ratio: float = 5,
             **kwargs: Any) -> None:  # Arrow

def __init__(self, direction: array-like = RIGHT, buff: float = 0,
             **kwargs: Any) -> None:  # Vector

def __init__(self, *args: Any, **kwargs: Any) -> None:  # DoubleArrow
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*args` | — | `[-1,0,0]`, `[1,0,0]` | (`Arrow` / `DoubleArrow`) 最初の2つの位置引数は `start` と `end`、つまり `Arrow(LEFT*2, RIGHT*2)`; `Mobject` も機能します |
| `stroke_width` | `float` | `6` | 線幅 (シャフト含む) |
| `buff` | `float` | `0.25` | 両端の内側への余白 — `Arrow` のデフォルトは **0.25** (`Line` は0) なので、先端は端点の完全に内側に止まります |
| `max_tip_length_to_length_ratio` | `float` | `0.25` | 先端長 / 矢印長の上限; 矢印が短いほど先端が自動的に縮小します、**手動で調整しないでください** |
| `max_stroke_width_to_length_ratio` | `float` | `5` | ストローク幅 / 矢印長の上限; 短い矢印が「太い塊」にならないようにします、**手動で調整しないでください** |
| `direction` | `array-like` | `RIGHT` | (`Vector`) 原点からの方向 / 終点座標 |
| `buff` | `float` | `0` | (`Vector`) 始点の余白; デフォルトでは原点ちょうどから始まります |

> **戻り値**: 矢印先端付きの線。共通メソッド: `Arrow.scale(factor, scale_tips=True)` (先端も一緒にスケールするかどうか)、`Arrow.get_normal_vector()`; `Vector.coordinate_label(integer_labels=True, n_dim=2, color=None)` は終点座標のラベル (`Matrix`) を返します。`DoubleArrow` は `Arrow` とまったく同じパラメータを取り、両端に先端が付くだけです。

#### サンプル: 通常の矢印、短く太い矢印、双方向矢印、ベクトル座標ラベル

4グループの矢印:

- 通常の長さの青い `Arrow`;
- 短くて太い赤い矢印 — `max_*_ratio` 上限が先端を縮小しストローク幅を自動的に制限するため、頭と胴体が比例を保ちます;
- 寸法線を示す紫の `DoubleArrow`;
- 下にある2つの `Vector`、右側は `coordinate_label()` で終点の隣に `(2, 1)` をラベル付けしています。

```python
from real_time_manim import Scene, Arrow, Vector, DoubleArrow, Text, \
    BLUE, RED, GREEN, TEAL, PURPLE, YELLOW, WHITE, GREY_B, UP, DOWN, UR, \
    Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ArrowsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # manimシーン「self」をRTMウィンドウ「win」にバインド
        title = Text("02-Arrow / Vector / DoubleArrow", font_size=30, color=YELLOW)
        title.to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— Arrow: 比率は自動制御され、短い線が頭でっかちにならない ——
        a1 = Arrow([-5.6, 2.0, 0], [0.6, 2.0, 0], color=BLUE, buff=0)   # 通常の長さ
        c1 = Text("Arrow(start, end, buff=0)", font_size=22, color=GREY_B).next_to(a1, DOWN, buff=0.15)
        win.play(Create(a1), FadeIn(c1), run_time=0.7)   # 通常の矢印+キャプションを描画

        a2 = Arrow([-5.6, 0.6, 0], [-2.4, 0.6, 0], color=RED, buff=0, stroke_width=14)   # 短くて太い: 先端比率が自動的に上限設定される
        c2 = Text("short arrow + stroke_width=14", font_size=22, color=GREY_B).next_to(a2, DOWN, buff=0.15)
        win.play(Create(a2), FadeIn(c2), run_time=0.7)   # 短く太い矢印+キャプションを描画

        # —— DoubleArrow: 両端に先端 ——
        da = DoubleArrow([3.4, 2.0, 0], [6.6, 2.0, 0], color=PURPLE, buff=0)   # 双方向 (寸法線、座標ラベルのために右に移動)
        c3 = Text("DoubleArrow", font_size=22, color=GREY_B).next_to(da, DOWN, buff=0.15)
        win.play(Create(da), FadeIn(c3), run_time=0.7)   # 双方向矢印+キャプションを描画

        # —— Vector: 原点から始まり + coordinate_labelが座標をラベル付け ——
        v = Vector([2.4, 1.4, 0], color=GREEN).shift([-4.8, -1.7, 0])   # 方向ベクトル (「原点」から方向へ)
        c4 = Text("Vector([2.4, 1.4])", font_size=22, color=GREY_B).move_to([-4.4, -3.0, 0])
        win.play(Create(v), FadeIn(c4), run_time=0.7)   # ベクトル+キャプションを描画

        v2 = Vector([2, 1, 0], color=TEAL)   # 原点に配置: coordinate_labelが終点のワールド座標を丸める
        lab = v2.coordinate_label(color=WHITE).next_to(v2.get_end(), UR, buff=0.2)   # 終点の隣にラベル (2, 1)
        c5 = Text("coordinate_label()", font_size=22, color=GREY_B).move_to([1.4, -0.9, 0])
        win.play(Create(v2), run_time=0.5)   # ベクトルを描画
        win.play(FadeIn(lab), FadeIn(c5), run_time=0.5)   # 座標ラベル+キャプション
        win.play(Wait(0.6))   # 0.6秒ポーズ
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 4グループの矢印が次々に現れます。

- 1行目は青い通常の矢印 (`buff=0` で先端が端点に揃います)。
- 2行目の赤い矢印は長さ3.2しかないのに `stroke_width=14` が指定されています — `max_*_ratio` 上限が先端を縮小しストローク幅を自動的に制限するため、バランスよく見えます。
- 右上の紫の `DoubleArrow` は両端に先端があり、「2点間の距離」を注釈する標準的な方法です。
- 下にある2つの `Vector` のうち、2番目は `coordinate_label()` で矢印先端の隣に `(2, 1)` 座標ラベルを配置します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02-Lines-and-Arrows-arrows.mp4" controls width="560"></video>

> 注意:
>
> - `Arrow` の `buff` はデフォルト **0.25** (`Line` は0); 先端を端点ちょうどに押し付けるには、明示的に `buff=0` と書きます。
> - 2つの `max_*_ratio` パラメータは「フールプルーフ」です — 短く太い矢印が変形しない唯一の理由なので、**減らさないでください**。
> - `Vector` は `buff=0` で原点に生成されます; 移動するには `.shift(...)` を使い、`coordinate_label()` は通常の `Matrix` を返すので、`.next_to(...)` で自分で配置します (サンプルがそうしています)。
> - **落とし穴**: `coordinate_label()` は**終点の現在のワールド座標**をラベル付けし、`integer_labels=True` のため丸めます — サンプルはベクトルを意図的に原点に置いて終点がちょうど `(2,1)` になるようにしています; ラベル付け前に `.shift(...)` すると、ラベルされるのはシフト後の座標です (このページのテストでは `shift([2.8,-2.6])` 後に `(5, -2)` とラベルされたことがあります)。

---

関連: [矢印の先端](02b-Arrow-Tips.md) · [角度と吹き出しボックス](04-Angles-and-Callout-Boxes.md) · [VMobject スタイル](07-VMobject-Styles.md)