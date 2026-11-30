# 直線と矢印 (2): 先端基底クラスと7つの矢印形状

[直線と矢印 (1)](02-Lines-and-Arrows.md) の続きです。`TipableVMobject` は「矢印の先端を付けられる」すべてのオブジェクトの基底クラスです（`Line` / `Arrow` / `Arc` / `Circle` はすべてこれを継承します）。このページではまず、その3つのコンストラクタ引数と、2つのメソッド `add_tip` / `get_tip` を説明し、次に7種類の交換可能な先端形状（`mobject/geometry/tips.py`）を示します。

先端はカスタム曲線であり、一般的なベジェ曲線のフォールバックを経由します。先端基底クラスと7つの矢印形状はレンダリング検証済み（2026-10-11）で、このページの2つのサンプルもレンダリング・検証済みです。

## 引数

### TipableVMobject: tip_length / add_tip / get_tip

```python
def __init__(self, tip_length: float = 0.35,
             normal_vector: Vector3DLike = [0, 0, 1],
             tip_style: dict | None = None, **kwargs: Any) -> None:  # TipableVMobject

def add_tip(self, tip: ArrowTip | None = None,
            tip_shape: type[ArrowTip] | None = None,
            tip_length: float | None = None,
            tip_width: float | None = None,
            at_start: bool = False) -> Self:  # TipableVMobject.add_tip

def get_tip(self) -> VMobject:  # TipableVMobject.get_tip
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `tip_length` | `float` | `0.35` | 先端の長さ（構築時に指定。`add_tip(tip_length=)` で上書き可能） |
| `normal_vector` | `array-like` | `OUT` (`[0,0,1]`) | 先端が置かれる平面の法線ベクトル。**変更しないでください** |
| `tip_style` | `dict \| None` | `None` | 先端スタイルの上書き辞書。通常は `None` のままにします |
| `tip` | `ArrowTip \| None` | `None` | (`add_tip`) **作成済みの先端インスタンス**を直接渡します。`tip_shape` とどちらか一方を選んでください |
| `tip_shape` | `type[ArrowTip] \| None` | `None` | (`add_tip`) **クラス自体**を渡します（括弧なし）。例: `ArrowSquareTip` |
| `tip_length` | `float \| None` | `None` | (`add_tip`) 構築時に指定した先端の長さを上書きします |
| `tip_width` | `float \| None` | `None` | (`add_tip`) 先端の幅を上書きします |
| `at_start` | `bool` | `False` | `True` = 先端を**始点側**に取り付けます（既定では終点側） |

> **戻り値**: `add_tip(...)` はオブジェクト自身を返します（チェーン可能で、`.animate` と併用できます）。`get_tip()` は先端オブジェクトを返します。**引数を取らない**ことに注意してください（`get_tip(0)` ではありません）。先端が2つある場合は終点側のものを返します。すべて取得するには `get_tips()` を使います（取り付けた順に返されます）。`TipableVMobject` は通常直接インスタンス化しません。代わりに `Line` / `Arc` などの準備済みオブジェクトでそのメソッドを呼び出します。

#### サンプル: 直線と円弧への先端の取り付け・取得・交換

5行あります。

- 1行目は**先端なし**の裸の直線です。
- 2行目は構築時に `tip_length=0.6` を指定し、`add_tip()` で先端を取り付け、`get_tip()` で取得して黄色に着色します（取得できたことを示します）。
- 3行目は `at_start=True` で左端に先端を取り付けます。
- 4行目は `tip=` で作成済みの四角形の先端を渡します。
- 右側では円弧にも終端（弧の始まり）に先端を取り付けています。

```python
from real_time_manim import Scene, Line, Arc, Text, \
    BLUE, RED, GREEN, TEAL, YELLOW, GREY_B, UP, DOWN, PI, \
    ArrowSquareTip, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipsBaseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        title = Text("02b-add_tip / get_tip / tip_length", font_size=30, color=YELLOW)
        title.to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— 直線には既定では先端がなく、add_tip() でその場で取り付ける ——
        ln1 = Line([-5.5, 2.0, 0], [0.5, 2.0, 0], color=BLUE, stroke_width=7)   # Line には既定では先端がない
        c1 = Text("Line (no tip yet)", font_size=22, color=GREY_B).next_to(ln1, DOWN, buff=0.15)
        win.play(Create(ln1), FadeIn(c1), run_time=0.6)   # 裸の直線とキャプションを描画

        # —— tip_length は構築時に指定。get_tip() で先端オブジェクトを取得 ——
        ln2 = Line([-5.5, 0.75, 0], [0.5, 0.75, 0], color=RED, stroke_width=7, tip_length=0.6)   # 構築時に tip_length を指定
        c2 = Text("tip_length=0.6 + add_tip() + get_tip()", font_size=20, color=GREY_B)
        c2.next_to(ln2, DOWN, buff=0.15)   # キャプションは下に配置
        win.play(Create(ln2), run_time=0.5)   # 最初に裸の直線を描画
        win.play(ln2.animate.add_tip(), run_time=0.5)   # tip_length=0.6 で先端を取り付け
        tip = ln2.get_tip()   # 取り付けた先端を取得（get_tip は引数を取らない）
        win.play(tip.animate.set_color(YELLOW), FadeIn(c2), run_time=0.4)   # 取得したことを示すため先端を黄色に着色

        # —— at_start: 始点側に先端を取り付ける ——
        ln3 = Line([-5.5, -0.5, 0], [0.5, -0.5, 0], color=GREEN, stroke_width=7)   # 始点は左側
        c3 = Text("add_tip(at_start=True)", font_size=22, color=GREY_B).next_to(ln3, DOWN, buff=0.15)
        win.play(Create(ln3), run_time=0.4)   # 最初に裸の直線を描画
        win.play(ln3.animate.add_tip(at_start=True), FadeIn(c3), run_time=0.5)   # 左端に先端を取り付け

        # —— tip=: 作成済みの先端インスタンスを直接渡す ——
        ln4 = Line([-5.5, -1.75, 0], [0.5, -1.75, 0], color=TEAL, stroke_width=7)   # 四角形の先端を取り付ける予定
        c4 = Text("add_tip(tip=ArrowSquareTip(...))", font_size=18, color=GREY_B)
        c4.next_to(ln4, DOWN, buff=0.15)   # キャプションは下に配置
        win.play(Create(ln4), run_time=0.4)   # 最初に裸の直線を描画
        win.play(ln4.animate.add_tip(tip=ArrowSquareTip(length=0.42)), FadeIn(c4), run_time=0.5)   # 作成済みの四角形の先端インスタンスを取り付け

        # —— どの円弧にも先端を付けられる（円弧の尾部に矢印） ——
        arc = Arc(radius=1.1, start_angle=-PI / 4, angle=PI / 2, color=YELLOW, stroke_width=7)
        arc.shift([4.6, 1.0, 0])   # 右上の円弧
        c5 = Text("arc.add_tip(tip_length=0.3)", font_size=22, color=GREY_B).move_to([4.6, -0.6, 0])
        win.play(Create(arc), run_time=0.5)   # 最初に円弧を描画
        win.play(arc.animate.add_tip(tip_length=0.3), FadeIn(c5), run_time=0.5)   # 円弧の尾部に先端を取り付け + キャプション
        win.play(Wait(0.6))   # 0.6秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 最初の4本の直線は `add_tip` の4つの使い方を示します。

- 裸の直線には先端がありません。
- 長さ `0.6` の先端を構築時に固定します（`get_tip()` で取得して黄色に着色するので、取得されたことが目に見えます）。
- `at_start=True` は先端をもう一方の端に取り付けます。
- `tip=ArrowSquareTip(...)` は作成済みのインスタンスを取り付けます。

右側は「先端は直線だけのものではない」ことを示します。`Arc` の尾部に先端を取り付け、キャプションで `tip_length=0.3` を示しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tips_base.mp4" controls width="560"></video>

> 注意:
>
> - `get_tip()` は**引数を取りません**（`get_tip(0)` と書かれた古い参照は誤りです）。すべての先端を取得するには `get_tips()` を使います。
> - `tip=` は**インスタンス**を、`tip_shape=` は**クラス**を取ります。`tip_shape=ArrowSquareTip` は括弧なし、`tip=ArrowSquareTip(length=0.42)` は括弧付きで書きます。
> - 構築時の `tip_length` と `add_tip(tip_length=)` が両方ある場合、後者が優先されます。
> - `Line` は既定では先端がありません。先端が最初から付いているのは `Arrow` です。`Line` に自動的に先端が現れるのを待たないでください。

### 7種類の先端形状: tip_shape の有効な値

```python
StealthTip(fill_opacity=1, stroke_width=3, length=0.175, start_angle=PI, **kwargs)
ArrowTriangleTip(fill_opacity=0, stroke_width=3, length=0.35, width=0.35, start_angle=PI, **kwargs)
ArrowTriangleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowCircleTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowCircleFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
ArrowSquareTip(fill_opacity=0, stroke_width=3, length=0.35, start_angle=PI, **kwargs)
ArrowSquareFilledTip(fill_opacity=1, stroke_width=0, **kwargs)
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `fill_opacity` | `float` | 中空 `0` / 塗りつぶし `1` | 塗りつぶすかどうか。`StealthTip` は既定で**塗りつぶし**（`1`）です |
| `stroke_width` | `float` | 中空 `3` / 塗りつぶし `0` | ストローク幅。塗りと補完関係にあります |
| `length` | `float` | `0.35`（`StealthTip` は `0.175`） | 先端の長さ。塗りつぶし版では `**kwargs` 経由で渡されます（検証済み: `ArrowTriangleFilledTip(length=0.5)` が有効） |
| `width` | `float` | `0.35` | 先端の幅。`ArrowTriangleTip` のみ明示的に指定。他の形状は「長さ=幅」か `**kwargs` 経由で渡されます |
| `start_angle` | `float` | `PI` | 先端の向き（ラジアン）。**変更しないでください** |

> **戻り値**: 先端クラス自体（`ArrowTip` のサブクラス。`ArrowTip` は `VMobject` を継承）。7種類はペアになっており、中空版は `fill_opacity=0 + stroke_width=3`、塗りつぶし版は `fill_opacity=1 + stroke_width=0` です。唯一の例外は `StealthTip` で、ペアとなる中空版がなく、塗りつぶしで出荷され、短く小さめです。

#### サンプル: 7種類の先端を1行ずつ比較

同じパラメータ（`buff=0`、`stroke_width=6`）の7本の青い矢印で、`tip_shape=` のみを変更し、クラス名を右側に列挙します。`tip_shape` は**クラス**（括弧なし）を取ることに注意してください。`StealthTip` は短い塗りつぶし先端で、3つの `Arrow*Tip` グループはそれぞれ中空版と塗りつぶし版のペアです。

```python
from real_time_manim import Scene, Arrow, Text, \
    StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip, \
    ArrowCircleTip, ArrowCircleFilledTip, ArrowSquareTip, ArrowSquareFilledTip, \
    YELLOW, GREY_B, UP, RIGHT, Create, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class TipShapesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # manim シーン "self" を RTM ウィンドウ "win" にバインド
        title = Text("02b-7 tip shapes (tip_shape=...)", font_size=30, color=YELLOW)
        title.to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        names = ["StealthTip", "ArrowTriangleTip", "ArrowTriangleFilledTip",
                 "ArrowCircleTip", "ArrowCircleFilledTip",
                 "ArrowSquareTip", "ArrowSquareFilledTip"]   # 7つの先端クラス名
        shapes = [StealthTip, ArrowTriangleTip, ArrowTriangleFilledTip,
                  ArrowCircleTip, ArrowCircleFilledTip,
                  ArrowSquareTip, ArrowSquareFilledTip]   # 7つのクラス自体（インスタンスではなくクラスを渡す）
        ys = [2.6, 1.7, 0.8, -0.1, -1.0, -1.9, -2.8]   # 7行のy座標
        for name, shape, y in zip(names, shapes, ys):   # 1行ずつ描画: 矢印 + 右側にクラス名
            a = Arrow([-5.2, y, 0], [2.2, y, 0], buff=0, stroke_width=6,
                      tip_shape=shape)   # tip_shape は「クラス」を取り、括弧なし
            lab = Text(name, font_size=22, color=GREY_B).next_to(a, RIGHT, buff=0.3)
            win.play(Create(a), FadeIn(lab), run_time=0.45)   # 矢印とクラス名キャプションを描画
        win.play(Wait(0.6))   # 0.6秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: `zip` が3つのリスト（クラス名、クラス、y座標）を並べ、7行をループします。各行は同じパラメータの青い矢印で、唯一の変数は `tip_shape=` です。クラス名が右側に固定されます。一目で比較できます。`StealthTip` は塗りつぶしで最も短い先端です。三角形 / 円 / 四角形のグループはそれぞれ、中空版（細いストローク）が上、塗りつぶし版（塗りつぶし）が下に配置されています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/02b-Arrow-Tips-tip_shapes.mp4" controls width="560"></video>

> 注意: `tip_shape=` は**クラスを取り、インスタンスを取りません**。`tip_shape=ArrowSquareTip()`（括弧付き）と書いた場合は `tip=ArrowSquareTip(...)` に切り替えてください。`Arrow` の既定の先端を別の形状に変更するには、`Arrow(..., tip_shape=...)` とします（このサンプルがまさにそれです）。スタイルをまとめて切り替える場合は、`tip_shape` を変数に保存して渡すのが最も手間がかかりません。

---

関連: [直線と矢印](02-Lines-and-Arrows.md) · [角度と呼び出しボックス](04-Angles-and-Callout-Boxes.md) · [VMobject スタイル](07-VMobject-Styles.md)