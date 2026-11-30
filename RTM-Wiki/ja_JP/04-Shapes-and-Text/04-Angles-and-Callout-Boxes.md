# 角度とコールアウトボックス（1）：角度とハイライトボックス

`Angle`/`RightAngle` は `line.py` にあり、コールアウトボックスのクラスは `shape_matchers.py` にあります。各サンプルは関数の**塗りつぶし可能なパラメータ**を一度ずつ変更し、比較のために1つの動画に連鎖させています。

## パラメータ

### `Angle`

```python
def __init__(self, line1: Line, line2: Line, radius: float | None = None, quadrant: AngleQuadrant = (1, 1), other_angle: bool = False, dot: bool = False, dot_radius: float | None = None, dot_distance: float = 0.55, dot_color: ParsableManimColor = WHITE, elbow: bool = False, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `line1` | `Line` | required | 最初の辺。**受け取る** 任意の `Line`/`Arrow`（サンプルでは両辺が同じ点から始まります） |
| `line2` | `Line` | required | 2番目の辺。1つのオブジェクトは1つの角度のマークにしか使用できません。2つの角度をマークするには2つのコピーを渡します |
| `radius` | `float \| None` | `None` | マーク用円弧の半径。**受け取る** 任意の正の数。省略時は2辺から導出されます（サンプルでは3つのケースで0.45から1.5を使用） |
| `quadrant` | `tuple[int, int]` | `(1, 1)` | 4つの象限のいずれかを選択：`(1,1)` / `(-1,1)` / `(1,-1)` / `(-1,-1)`。サンプルでは4つすべてを描画します |
| `other_angle` | `bool` | `False` | もう一方の側（優角）を描画します。サンプルでは `True` で大きな赤い円弧を表示 |
| `dot` | `bool` | `False` | 円弧の内側に点を追加します（「角の大きさ」を示すため） |
| `dot_radius` | `float \| None` | `None` | 点の半径。省略時は円弧半径の1/10 |
| `dot_distance` | `float` | `0.55` | 点の相対位置：0は頂点、1は円弧上 |
| `dot_color` | `ManimColor` | `WHITE` | 点の色（サンプルでは黄色の点を使用） |
| `elbow` | `bool` | `False` | 円弧の代わりに直角エルボを使用（直角を描く最も簡単な方法） |
| `get_value(degrees=False)` | method | — | **使用しないでください**：ManimCE 0.21の上流バグ — `Angle` には `angle_value` 属性がないため、両方のエンジンがクラッシュします。角度を読み取るには、2辺の `get_angle()` の差分を使用してください（サンプルの最後のブロックがまさにそれを行っています） |

#### サンプル：半径 / 4つの象限 / 優角 / 点 / 直角エルボ

1行に4つの `quadrant` 値、次に `other_angle=True`、`dot` ファミリ、`elbow=True` を順に表示し、各セルにパラメータキャプションを付けます。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のManimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("04-Angle", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き込む

        # —— 4つの象限値：同じ角度、マーク用円弧を異なる象限に描画 ——
        quads = [(1, 1), (-1, 1), (1, -1), (-1, -1)]   # "quadrant"パラメータ
        for i, q in enumerate(quads):
            l1 = Line(ORIGIN, RIGHT * 1.6)   # "line1"パラメータ
            l2 = Line(ORIGIN, UP * 1.6)   # "line2"パラメータ
            ang = Angle(l1, l2, radius=0.45, quadrant=q, color=ORANGE)   # "radius / quadrant"パラメータ
            grp = VGroup(l1, l2, ang).move_to([-4.3 + i * 2.6, 1.5, 0])
            cap = Text("quadrant=%s" % (q,), font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
            win.play(Create(grp), FadeIn(cap), run_time=0.5)   # 角度を1つずつ描画 + 象限キャプション

        # —— other_angle（優角）+ dotファミリ：円弧内に点を追加し、半径・位置・色を変更 ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        big = Angle(l1, l2, radius=1.5, other_angle=True, color=RED)   # "other_angle=True"パラメータ
        grp = VGroup(l1, l2, big).move_to([-1.4, -1.6, 0])
        cap = Text("other_angle=True", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=0.5)   # 優角 + キャプション

        l1b = Line(ORIGIN, RIGHT * 1.6)   # 2番目の辺の別のコピー（1つのオブジェクトは1つの角度しかマークできない）
        l2b = Line(ORIGIN, UP * 1.6)
        marked = Angle(l1b, l2b, radius=1.0, dot=True, dot_radius=0.12,
                       dot_distance=0.75, dot_color=YELLOW, color=TEAL)   # "dot / dot_radius / dot_distance / dot_color"パラメータ
        grp2 = VGroup(l1b, l2b, marked).move_to([1.6, -1.6, 0])
        cap2 = Text("dot=True dot_distance=0.75", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=0.5)   # 点付き + キャプション

        # —— elbow=True：円弧の代わりに直角エルボ；get_value()は角度値を読み出す ——
        l1c = Line(ORIGIN, RIGHT * 1.6)
        l2c = Line(ORIGIN, UP * 1.6)
        elbow = Angle(l1c, l2c, radius=0.6, elbow=True, color=PURPLE)   # "elbow=True"パラメータ
        grp3 = VGroup(l1c, l2c, elbow).move_to([4.4, -1.6, 0])
        # get_value()はManimCE 0.21の上流で壊れています（Angleにはangle_value属性がなく、
        # 両方のエンジンがクラッシュ）、ここでは2辺の方向角の差から同じ値を読み取ります
        deg = (l2c.get_angle() - l1c.get_angle()) % (2 * PI)
        cap3 = Text("elbow=True (%.1f deg)" % (deg / PI * 180),
                    font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)   # 2つの方向角の差 = 90.0
        win.play(Create(grp3), FadeIn(cap3), run_time=0.6)   # エルボ + 角度読み出し
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2：Angle.from_three_points —— 3点からの角度 ======
```

このコードの動作：最初の行は同じ2辺を持つ4つのグループで、`quadrant` だけを変更します。4つの象限のマーク用円弧が次々に現れ、一目でこのパラメータが「円弧がどの側に描かれるか」を選ぶことがわかります。その後：

- `other_angle=True` は反対側に赤い優角を描画します；
- `dot=True`+`dot_radius`+`dot_distance`+`dot_color` は円弧の内側に点を配置し、その位置・大きさ・色はすべて調整可能です；
- 最後に、`elbow=True` は円弧を直角エルボに置き換え、2辺の方向角の差から `90.0` をキャプションに読み出します（`get_value()` 自体は上流で壊れています。パラメータ表を参照）。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle.mp4" controls width="560"></video>

> 注意：`radius` を省略すると2辺から導出されます。非常に短い辺ではマーク用円弧が頂点に張り付くため、固定サイズにしたい場合は明示的に渡してください。`quadrant` と `other_angle` は別物です — 前者は象限を選び、後者は「補角側」を選びます。これらを組み合わせると4方向すべての描画方法を網羅できます。

### `Angle.from_three_points`

```python
@classmethod
def from_three_points(cls, A: Point3DLike, B: Point3DLike, C: Point3DLike, **kwargs) -> Angle:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `A` | `Point3DLike` | required | 最初の辺の端点（頂点ではない） |
| `B` | `Point3DLike` | required | **頂点**：角度はBでマークされ、2辺はB→AとB→Cです |
| `C` | `Point3DLike` | required | 2番目の辺の端点 |
| `**kwargs` | — | — | 残りのパラメータは `Angle` と同じです（サンプルでは `radius=0.7, color=GOLD` を指定） |

#### サンプル：3点から角度をマークする

画面に3つの白い点でA/B/Cを配置し、角度は中間の点Bでマークされます — 最初に `Line` を描く必要はありません。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AngleThreePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のManimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("04-Angle.from_three_points", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き込む

        a = ORIGIN + LEFT * 2.2 + DOWN * 1.2   # "A"パラメータ：開始点
        b = ORIGIN + LEFT * 0.2 + DOWN * 1.2   # "B"パラメータ：頂点
        c = ORIGIN + RIGHT * 0.6 + UP * 0.8   # "C"パラメータ：終了点
        dots = VGroup(Dot(a, radius=0.07, color=WHITE), Dot(b, radius=0.07, color=WHITE),
                      Dot(c, radius=0.07, color=WHITE))   # 3つの頂点を小さな点でマーク
        ang = Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)   # 3点からの角度（Bが頂点）
        cap = Text("Angle.from_three_points(A, B, C)", font_size=20, color=GREY_B).to_edge(DOWN, buff=1.0)
        win.play(FadeIn(dots), run_time=0.4)   # 最初に点を表示
        win.play(Create(ang), FadeIn(cap), run_time=0.7)   # 次に角度を描画
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル3：RightAngle —— 直角マークの長さと色 =====
```

このコードの動作：`a`/`b`/`c` は3つの画面座標です。最初に `FadeIn(dots)` で3つの点を描画して（位置確認のため）、次に `Angle.from_three_points(a, b, c, radius=0.7, color=GOLD)` — **角度は中間の点Bでマークされ**、2辺はB→AとB→Cとなります。`**kwargs` は `Angle` とまったく同じなので、半径、色、`dot` などはすべて機能します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-angle3p.mp4" controls width="560"></video>

> 注意：3点の順序は A（一方の辺上の点）→ B（頂点）→ C（もう一方の辺上の点）なので、頂点を中央に置いてください。順序を入れ替えると角度は別の点でマークされ、それが画像ですぐにわかります。

### `RightAngle`

```python
def __init__(self, line1: Line, line2: Line, length: float | None = None, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `line1` | `Line` | required | 最初の辺 |
| `line2` | `Line` | required | 2番目の辺 |
| `length` | `float \| None` | `None` | 小さな正方形コーナーの辺の長さ。**受け取る** 任意の正の数。省略時は2辺から導出されます（サンプルでは0.25 / 0.6 / 省略を使用） |
| `**kwargs` | — | — | 色などの共通パラメータ（サンプルでは赤/緑/青を使用） |

#### サンプル：0.25 / 0.6 / デフォルトの小さな正方形コーナー

同じ直角を `length` と色だけを変えて3つ表示：`0.25`、`0.6`、そして渡さない（自動）。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RightAngleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のManimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("04-RightAngle", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き込む

        # —— 長さを明示的に0.25 / 0.6とし、異なる色で指定 ——
        l1 = Line(ORIGIN, RIGHT * 1.6)
        l2 = Line(ORIGIN, UP * 1.6)
        small = RightAngle(l1, l2, length=0.25, color=RED)   # "length=0.25"パラメータ
        grp = VGroup(l1, l2, small).move_to([-2.6, 0.8, 0])
        cap = Text("length=0.25", font_size=18, color=GREY_B).next_to(grp, DOWN, buff=0.25)
        win.play(Create(grp), FadeIn(cap), run_time=0.5)   # 小さい直角マーク + キャプション

        l3 = Line(ORIGIN, RIGHT * 1.6)
        l4 = Line(ORIGIN, UP * 1.6)
        big = RightAngle(l3, l4, length=0.6, color=GREEN)   # "length=0.6"パラメータ
        grp2 = VGroup(l3, l4, big).move_to([1.2, 0.8, 0])
        cap2 = Text("length=0.6", font_size=18, color=GREY_B).next_to(grp2, DOWN, buff=0.25)
        win.play(Create(grp2), FadeIn(cap2), run_time=0.5)   # 大きい直角マーク + キャプション

        # —— 長さを省略：2辺から導出 ——
        l5 = Line(ORIGIN, RIGHT * 1.6)
        l6 = Line(ORIGIN, UP * 1.6)
        auto = RightAngle(l5, l6, color=BLUE)   # lengthを渡さない（デフォルトNone）
        grp3 = VGroup(l5, l6, auto).move_to([4.6, 0.8, 0])
        cap3 = Text("length=None (auto)", font_size=18, color=GREY_B).next_to(grp3, DOWN, buff=0.25)
        win.play(Create(grp3), FadeIn(cap3), run_time=0.5)   # 自動長さ + キャプション
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル4：SurroundingRectangle —— 色 / buff / 角の半径 ======
```

このコードの動作：3つの直角を横に並べます。`length` は0.25から0.6、省略へと進み、小さな正方形コーナーはパラメータに応じて大きくなり、最終的には2辺から導出されたサイズになります。色は赤/緑/青で、`**kwargs` も通常どおり機能することを確認します。これは `Angle(..., elbow=True)` の省略形であり、この方法で直角を描くと円弧半径を手動調整するよりも手間がかかりません。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-rightangle.mp4" controls width="560"></video>

> 注意：`length` は正方形コーナーの2つの短い辺の**辺の長さ**（半径ではありません）です。大きすぎると2辺自体の長さを超えて、角度を「包み込む」ように見えます。2辺が特に短い場合は、小さめの明示的な値を渡してください。

### `SurroundingRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor = PURE_YELLOW, buff: float | tuple[float, float] = SMALL_BUFF, corner_radius: float = 0.0, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | required | 枠で囲むオブジェクト。**受け取る** 任意の数。複数のオブジェクトでは**全体のバウンディングボックス**を使用します（サンプルでは1つと2つを各1回） |
| `color` | `ManimColor` | `PURE_YELLOW` | 枠の色（サンプルでは赤/ティールを各1回使用） |
| `buff` | `float \| tuple[float, float]` | `SMALL_BUFF` (0.1) | オブジェクトからの距離。`(水平, 垂直)` のペアも渡せます |
| `corner_radius` | `float` | `0.0` | 角の半径。0は鋭い角を意味します |

#### サンプル：単一オブジェクト / 大きなbuffと角丸 / 2つのオブジェクト

左から右へ：デフォルトの枠、`buff=0.45` と角丸、「2つのオブジェクトを一緒に囲む」（全体のバウンディングボックス）。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurroundingDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のManimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("04-SurroundingRectangle", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き込む

        # —— 単一オブジェクト：デフォルトの明るい黄色、buff 0.1、角丸なし ——
        sq = Square(side_length=1.4, color=BLUE, fill_opacity=0.5).move_to([-3.4, 1.2, 0])
        f1 = SurroundingRectangle(sq)   # "*mobjects"パラメータでオブジェクト1つ
        cap = Text("SurroundingRectangle(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, f1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.4)   # まず枠で囲むオブジェクトを描画
        win.play(Create(f1), FadeIn(cap), run_time=0.5)   # 次にデフォルトの枠 + キャプション

        # —— より大きなbuff + 角丸 + 異なる色 ——
        ci = Circle(radius=0.7, color=GREEN, fill_opacity=0.5).move_to([0, 1.2, 0])
        f2 = SurroundingRectangle(ci, color=RED, buff=0.45, corner_radius=0.25)   # "color / buff / corner_radius"パラメータ
        cap2 = Text("buff=0.45 corner_radius=0.25", font_size=18, color=GREY_B).next_to(VGroup(ci, f2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.4)
        win.play(Create(f2), FadeIn(cap2), run_time=0.5)   # 広くて角丸の枠 + キャプション

        # —— 複数のオブジェクト：全体のバウンディングボックスを取る ——
        tri = Triangle(color=PURPLE, fill_opacity=0.5).scale(0.6).move_to([3.0, 1.0, 0])
        dot = Dot(point=[4.6, 1.8, 0], radius=0.1, color=ORANGE)
        f3 = SurroundingRectangle(tri, dot, color=TEAL, buff=0.2)   # "*mobjects"パラメータで2つのオブジェクト：全体のバウンディングボックス
        cap3 = Text("SurroundingRectangle(tri, dot)", font_size=18, color=GREY_B).next_to(VGroup(tri, dot, f3), DOWN, buff=0.25)
        win.play(Create(tri), FadeIn(dot), run_time=0.4)
        win.play(Create(f3), FadeIn(cap3), run_time=0.5)   # 全体のバウンディングボックス + キャプション
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル5：BackgroundRectangle —— 背景 / ストローク / 不透明度 / buff ===
```

このコードの動作：3つの枠が順に表示されます。

- 1つ目は何も渡さず、デフォルトの明るい黄色、buff 0.1、鋭い角になります。
- 2つ目は `buff` を0.45に上げ、`corner_radius` を0.25に設定し、赤に切り替えます。すると枠はオブジェクトからはっきりと離れ、角が丸くなります。
- 3つ目は2つのオブジェクト（三角形 + 点）を一度に渡し、枠は両方を囲みます — `*mobjects` が集めるオブジェクトがいくつであっても、それが使用する全体のバウンディングボックスです。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-surrounding.mp4" controls width="560"></video>

> 注意：`buff` は `(水平, 垂直)` のペアも渡せ、2方向を個別に調整できます。枠はストロークのみを描画し（塗りなし）、オブジェクトに重ねてもコンテンツを隠しません — 本当に隠したい場合は `z_index` と組み合わせるか、`BackgroundRectangle` に切り替えてください。

### `BackgroundRectangle`

```python
def __init__(self, *mobjects: Mobject, color: ParsableManimColor | None = None, stroke_width: float = 0, stroke_opacity: float = 0, fill_opacity: float = 0.75, buff: float | tuple[float, float] = 0, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject...` | required | 背後に敷くオブジェクト。複数可（1つのバウンディングボックスとして敷かれます） |
| `color` | `ManimColor \| None` | `None`（黒として扱われる） | 背景色。省略時は黒の背景で、暗い画像の上での可読性向上に適しています |
| `stroke_width` | `float` | `0` | 背景ブロックのストローク幅。0はストロークなし |
| `stroke_opacity` | `float` | `0` | ストロークの不透明度 |
| `fill_opacity` | `float` | `0.75` | 塗りの不透明度。0.75 = 背景の25%が透けて見えます |
| `buff` | `float \| tuple[float, float]` | `0` | オブジェクトよりどれだけ大きいか |

#### サンプル：デフォルトの黒い背景 / 色付きでストローク付き / より大きなbuff

3つの背景：デフォルト（75%の黒）、半透明のストローク付き紫、そしてより大きな `buff` を持つティール。テキストより一回り大きいリングになります。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のManimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("04-BackgroundRectangle", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き込む

        # —— デフォルト：白テキストの下に75%不透明な黒背景 ——
        t1 = Text("readable", font_size=34, color=WHITE).move_to([-3.0, 1.2, 0])
        b1 = BackgroundRectangle(t1)   # デフォルトのパラメータ値：color=None（黒として扱われる）、fill_opacity=0.75、buff=0
        win.play(FadeIn(b1), run_time=0.4)   # 最初に背景を敷く
        win.play(FadeIn(t1), run_time=0.4)   # 次にテキストを追加

        # —— 色を変更 + ストロークを追加 + 不透明度を調整 ——
        t2 = Text("tinted", font_size=34, color=WHITE).move_to([1.4, 1.2, 0])
        b2 = BackgroundRectangle(t2, color=PURPLE, stroke_width=4, stroke_opacity=1,
                                 fill_opacity=0.5)   # "color / stroke_width / stroke_opacity / fill_opacity"パラメータ
        win.play(FadeIn(b2), run_time=0.4)
        win.play(FadeIn(t2), run_time=0.4)

        # —— より大きなbuff：背景はテキストより一回り大きいリング ——
        t3 = Text("padded", font_size=34, color=WHITE).move_to([-1.0, -1.4, 0])
        b3 = BackgroundRectangle(t3, color=TEAL, fill_opacity=0.9, buff=0.35)   # "buff=0.35"パラメータ
        cap = Text("buff=0.35", font_size=18, color=GREY_B).next_to(VGroup(t3, b3), DOWN, buff=0.25)
        win.play(FadeIn(b3), FadeIn(cap), run_time=0.4)
        win.play(FadeIn(t3), run_time=0.4)   # 背景はテキストより一回り大きいリング
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル6：Cross / Underline —— 否定する2つの方法 ====================
```

このコードの動作：各ブロックは「最初に `FadeIn` で背景ブロック、次に `FadeIn` でテキスト」という順序であり、その順序が重なり順になります。

- 1つ目は何も渡しません：75%不透明な黒背景（暗い画像では必ずしも見えませんが、明るい色に切り替えるかストロークを追加すると明らかになります）。
- 2つ目は紫に切り替え、4pxのストロークを追加し、塗りを0.5に下げます。
- 3つ目は `buff` を0.35に設定し、背景ブロックはテキストより全方向に一回り大きいリングになります。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-background.mp4" controls width="560"></video>

> 注意：背景は**独立したmobject**なので、すでにシーンにあるものを覆うには後からソートする必要があります（`add` の順序または `z_index`）。デフォルトの `color=None` は黒として扱われ、純黒の背景ではほとんど見えません — それが暗い画像上で「可読性を向上させる」という用途にぴったりです。

### `Cross` / `Underline`

```python
def __init__(self, mobject: Mobject | None = None, stroke_color: ParsableManimColor = RED, stroke_width: float = 6.0, scale_factor: float = 1.0, **kwargs) -> None:   # Cross
def __init__(self, mobject: Mobject, buff: float = SMALL_BUFF, **kwargs) -> None:                                                                                     # Underline
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `Cross.mobject` | `Mobject \| None` | `None` | 打ち消すオブジェクト：十字の位置とサイズはそれに従います。省略時はデフォルトサイズの十字が得られます |
| `Cross.stroke_color` | `ManimColor` | `RED` | 十字の色 |
| `Cross.stroke_width` | `float` | `6.0` | ストローク幅 |
| `Cross.scale_factor` | `float` | `1.0` | 打ち消されるオブジェクトに対する相対スケール |
| `Underline.mobject` | `Mobject` | required | 下線を引くオブジェクト：線の長さは自動的にその幅と等しくなります |
| `Underline.buff` | `float` | `SMALL_BUFF` (0.1) | オブジェクトからの垂直距離 |

#### サンプル：十字の色 / 幅 / スケール + 2つの下線のbuff

左に2つの十字（デフォルト vs 太くて黄色で1.4倍スケール）、右に2つの下線（テキストにぴったり vs 離れている）。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Line, Arrow, Dot, Square, Circle, Triangle, Text, VGroup,
    Angle, RightAngle, SurroundingRectangle, BackgroundRectangle, Cross, Underline,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CrossUnderlineDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のManimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("04-Cross / Underline", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書き込む

        # —— Cross：位置とサイズは打ち消されるオブジェクトによって決まる ——
        sq = Square(side_length=1.2, color=BLUE, fill_opacity=0.5).move_to([-3.4, 0.6, 0])
        x1 = Cross(sq)   # "mobject=sq"パラメータ：十字は正方形の上にあり、サイズは正方形に従う
        cap1 = Text("Cross(sq)", font_size=18, color=GREY_B).next_to(VGroup(sq, x1), DOWN, buff=0.25)
        win.play(Create(sq), run_time=0.4)
        win.play(Create(x1), FadeIn(cap1), run_time=0.5)

        # —— 異なる色 / 幅 / スケール ——
        ci = Circle(radius=0.6, color=GREEN, fill_opacity=0.5).move_to([0, 0.6, 0])
        x2 = Cross(ci, stroke_color=YELLOW, stroke_width=14, scale_factor=1.4)   # "stroke_color / stroke_width / scale_factor"パラメータ
        cap2 = Text("stroke_width=14 scale_factor=1.4", font_size=18, color=GREY_B).next_to(VGroup(ci, x2), DOWN, buff=0.25)
        win.play(Create(ci), run_time=0.4)
        win.play(Create(x2), FadeIn(cap2), run_time=0.5)

        # —— Underline：幅とbuffのみを指定（長さはオブジェクトの幅に従う） ——
        t = Text("underlined", font_size=34, color=WHITE).move_to([3.4, 0.6, 0])
        u1 = Underline(t, buff=0.08, color=RED)   # "buff=0.08"パラメータ
        cap3 = Text("Underline(t, buff=0.08)", font_size=18, color=GREY_B).next_to(VGroup(t, u1), DOWN, buff=0.35)
        win.play(FadeIn(t), run_time=0.4)
        win.play(Create(u1), FadeIn(cap3), run_time=0.5)

        t2 = Text("loose", font_size=34, color=WHITE).move_to([3.4, -1.6, 0])
        u2 = Underline(t2, buff=0.5, color=ORANGE)   # "buff=0.5"パラメータ：テキストから遠い
        cap4 = Text("buff=0.5", font_size=18, color=GREY_B).next_to(VGroup(t2, u2), DOWN, buff=0.35)
        win.play(FadeIn(t2), run_time=0.4)
        win.play(Create(u2), FadeIn(cap4), run_time=0.5)
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：`Cross(sq)` の十字は自動的に正方形いっぱいに広がります。2番目の十字は黄色に切り替わり、ストローク幅14、`scale_factor=1.4` で、円よりも明らかに大きく太くなります。`Underline` はオブジェクトと `buff` のみを取ります — 線の長さは常にオブジェクトの幅と等しいので、`buff=0.08` はテキストにぴったり寄り添い、`buff=0.5` は遠くに離れます。並べて見ると `buff` パラメータが一目瞭然です。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/04-Angles-and-Callout-Boxes-cross.mp4" controls width="560"></video>

> 注意：`Cross` の `scale_factor` は**打ち消されるオブジェクト**のサイズに対する相対的なもので、絶対長ではありません。`Underline` の色/幅を変更するには `**kwargs`（`color=`、`stroke_width=`）を通して行い、長さはそのままにしてください。

---

関連：[角度とコールアウトボックス（2）](04b-Labeled-Annotations.md) · [線と矢印](02-Lines-and-Arrows.md) · [VMobjectスタイル](07-VMobject-Styles.md)