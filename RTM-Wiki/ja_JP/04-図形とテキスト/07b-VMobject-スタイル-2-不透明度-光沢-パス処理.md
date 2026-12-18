# VMobject スタイル (2): 不透明度、光沢、パス処理

[VMobject スタイル (1)](07-VMobject-スタイル-1-塗り-ストローク-オブジェクト全体のスタイル.md) の続きです。残りの `VMobject` スタイルメソッド — 不透明度、光沢グラデーション、パスのスムージング/トリミング、端点スタイルなどです。各メソッドに 1 つのサンプルを用意し、各サンプルではそのメソッドの**塗りつぶし可能なパラメータ**をすべて 1 回変更します。

## 引数

### `VMobject.set_opacity`

```python
def set_opacity(self, opacity: float, family: bool = True) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `opacity` | `float` | required | 0 から 1。**受け付ける** 0 から 1 の任意の数値。塗りとストロークを同時に変更する（サンプルでは 0.25 / 0.6 / 1.0 を比較） |
| `family` | `bool` | `True` | サブモブジェクトにも変更を適用するかどうか。`True` ではコンテナとそのサブモブジェクトがすべて低下する。`False` ではコンテナ自体のみが変化し、サブモブジェクトは自身の不透明度を維持する（サンプルでは両者を並べて比較） |

#### サンプル: 3 段階の不透明度 + `family` の 2 つの値

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("07b-set_opacity", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— 3 段階の不透明度: 0.25 / 0.6 / 1.0 (呼び出さない場合は 1.0) ——
        for i, op in enumerate([0.25, 0.6, 1.0]):
            sq = Square(side_length=1.3, color=BLUE).set_fill(BLUE, 0.9)
            sq.move_to([-4.0 + i * 1.8, 1.3, 0])
            sq.set_opacity(op)   # 「opacity」引数: 塗りとストロークが一緒に変化
            cap = Text("opacity=%.2f" % op, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 1 つずつ描画 + キャプション

        # —— family: 同じ VGroup 上で、True はサブモブジェクトも変更、False はコンテナのみ変更 ——
        g1 = VGroup(Square(side_length=0.9, color=GREEN).set_fill(GREEN, 0.9),
                    Circle(radius=0.5, color=GREEN).set_fill(GREEN, 0.9))
        g1.arrange(RIGHT, buff=0.3).move_to([-2.6, -1.4, 0])
        g1.set_opacity(0.3, family=True)   # 「family=True」引数: コンテナとサブモブジェクトが一緒に低下
        cap1 = Text("family=True", font_size=18, color=GREY_B).next_to(g1, DOWN, buff=0.2)
        win.play(FadeIn(g1), FadeIn(cap1), run_time=1.0)   # 両方のサブモブジェクトがフェード

        g2 = VGroup(Square(side_length=0.9, color=ORANGE).set_fill(ORANGE, 0.9),
                    Circle(radius=0.5, color=ORANGE).set_fill(ORANGE, 0.9))
        g2.arrange(RIGHT, buff=0.3).move_to([2.6, -1.4, 0])
        g2.set_opacity(0.3, family=False)   # 「family=False」引数: コンテナのみが変化
        cap2 = Text("family=False", font_size=18, color=GREY_B).next_to(g2, DOWN, buff=0.2)
        win.play(FadeIn(g2), FadeIn(cap2), run_time=1.0)   # サブモブジェクトは自身の 0.9 を維持
        win.play(Wait(1.6))   # 2 つのグループを比較するために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 2: set_sheen / set_sheen_direction —— 光沢グラデーション =======
```

このコードの動作: 最初の行の 3 つの正方形は `opacity` が 0.25 / 0.6 / 1.0 となり、右に行くほど不透明になります。

下の 2 つの `VGroup`（正方形 + 円）はどちらも 0.3 を使用し、唯一の違いは `family` です。左側の `True` はサブモブジェクトもフェードさせ、右側の `False` はコンテナ自体のみを変更し、2 つのサブモブジェクトは自身の 0.9 を維持するため、依然として不透明に見えます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-opacity.mp4" controls width="560"></video>

> 注意: `set_opacity` は塗りとストロークを**同時に**変更します。これが `set_fill(BLUE, 0.3)` との違いです。リーフオブジェクトでは `family` に目に見える違いはありません。コンテナ（`VGroup`/`Text`）でのみ 2 つの値を区別できます。

### `VMobject.set_sheen`

```python
def set_sheen(self, factor: float, direction: Vector3DLike | None = None, family: bool = True) -> Self:
def set_sheen_direction(self, direction: Vector3DLike, family: bool = True) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `factor` | `float` | required | 光沢の強さ。0 でオフ（フラットカラーに戻る）。0.2 から 1.5 が一般的な範囲。サンプルでは 0.0 / 0.6 / 1.5 を使用 |
| `direction` | `array-like \| None` | `None` | グラデーションの方向。省略時はオブジェクトの既存の `sheen_direction` を再利用。サンプルでは `UP` / `RIGHT` をそれぞれ 1 回使用 |
| `family` | `bool` | `True` | サブモブジェクトにも適用するかどうか |
| `set_sheen_direction(direction, family=True)` | method | — | 方向のみを変更し、強さには最後の `factor` を再利用（サンプルでは最初に `set_sheen(1.0, UP)` を呼び、その後方向を `DOWN` に変更） |

#### サンプル: 3 段階の強さ + 2 つの方向 + 方向のみの変更

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SheenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("07b-set_sheen", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— factor の 3 段階 ——
        for i, f in enumerate([0.0, 0.6, 1.5]):
            sq = Square(side_length=1.2, color=BLUE).set_fill(BLUE, 1.0)
            sq.move_to([-4.0 + i * 1.7, 1.3, 0])
            sq.set_sheen(f, direction=UP)   # 「factor / direction=UP」引数
            cap = Text("factor=%.1f" % f, font_size=18, color=GREY_B).next_to(sq, DOWN, buff=0.2)
            win.play(Create(sq), FadeIn(cap), run_time=1.0)   # 0 でオフ / 0.6 / 1.5

        # —— 方向を RIGHT に切り替え、光沢が左から右へ ——
        sq2 = Square(side_length=1.2, color=TEAL).set_fill(TEAL, 1.0).move_to([1.4, -1.2, 0])
        sq2.set_sheen(1.0, direction=RIGHT)   # 「direction=RIGHT」引数
        cap2 = Text("direction=RIGHT", font_size=18, color=GREY_B).next_to(sq2, DOWN, buff=0.2)
        win.play(Create(sq2), FadeIn(cap2), run_time=1.0)

        # —— set_sheen_direction: 方向のみを変更し、強さには最後の factor を再利用 ——
        sq3 = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 1.0).move_to([4.4, -1.2, 0])
        sq3.set_sheen(1.0, direction=UP)   # 最初に UP を使用
        sq3.set_sheen_direction(DOWN)   # その後方向のみを変更（family は既定で True）
        cap3 = Text("set_sheen_direction(DOWN)", font_size=18, color=GREY_B).next_to(sq3, DOWN, buff=0.2)
        win.play(Create(sq3), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # グラデーションの方向を確認するために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 3: make_smooth —— ポリラインを滑らかな曲線に変える ======
```

このコードの動作: 上の 3 つの青い正方形は `factor` のみが異なります。0 はフラットカラー、0.6 はかすかなハイライト、1.5 はほぼ白から青へのグラデーションになります。

下の 2 つは方向を単独で示しています。`direction=RIGHT` のティールの正方形は左から右へのグラデーションになります。紫の正方形は最初に `set_sheen(1.0, UP)` を呼び、その後 `set_sheen_direction(DOWN)` で方向を反転させます。強さを再度渡す必要はありません。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-sheen.mp4" controls width="560"></video>

> 注意: 光沢は**塗り**のグラデーションです。ストロークは関与しません。`direction` はグラデーションの向きを指定します（ハイライトは**反対側**の端にあります）。そのため `UP` は「上が明るく、下に向かって暗くなる」ように見えます。マルチストップのカスタムグラデーションカラーも描画できます（エンジンは最初と最後のストップを取得し、ネイティブの線形グラデーションを実行します）。

### `VMobject.make_smooth`

```python
def make_smooth(self) -> Self:
```

引数はありません。オブジェクトに対して直接呼び出します。現在のパスの角点を滑らかなアンカーに変換します（`change_anchor_mode("smooth")` と同等）。「ポリラインを曲線に変える」ためのものです。

#### サンプル: 同じポリライン、未加工とスムージング済みを並べて

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeSmoothDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("07b-make_smooth", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        verts = [[-3.2, 1.0, 0], [-1.6, -0.6, 0], [-0.2, 1.2, 0], [1.4, -0.4, 0]]   # ポリラインの頂点
        raw = Polygon(*verts, color=GREY_B, stroke_width=5)   # 未加工（角がある）
        smoothed = Polygon(*verts, color=GREEN, stroke_width=5)   # スムージングするコピー
        smoothed.make_smooth()   # 角点を滑らかなアンカーに変換: ポリラインが曲線になる
        raw.shift(DOWN * 1.4)   # 上: 未加工
        smoothed.shift(DOWN * 1.4)
        cap1 = Text("jagged (raw)", font_size=20, color=GREY_B).next_to(raw, LEFT, buff=0.35)
        cap2 = Text("make_smooth()", font_size=20, color=GREEN).next_to(smoothed, RIGHT, buff=0.35)
        win.play(Create(raw), FadeIn(cap1), run_time=1.2)   # まずポリラインを見る
        win.play(Create(smoothed), FadeIn(cap2), run_time=1.2)   # その後スムージング後の同じパス
        win.play(Wait(1.6))   # 比較するために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 4: make_jagged —— 滑らかな曲線をポリラインに戻す ===
```

このコードの動作: 同じ頂点セットが 2 回描画されます。グレーのものは角を維持し、緑のものは `make_smooth()` を呼び出します。2 つのパスは順番に描画され、緑のものは元の各角で弧状に膨らみます。これが「ポリラインを曲線に変える」です。頂点の数と位置は変わらず、アンカーモードのみが異なります。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-smooth.mp4" controls width="560"></video>

> 注意: `make_smooth()` はオブジェクトを**その場で**変更します（`self` を返すのでチェーン可能です）。元のポリラインを保持するには `poly.copy().make_smooth()` を使用します。

### `VMobject.make_jagged`

```python
def make_jagged(self) -> Self:
```

引数はありません。`make_smooth()` の逆です。滑らかなアンカーを角に戻します（`change_anchor_mode("jagged")` と同等）。

#### サンプル: 同じ円、未加工と「ポリライン版」

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MakeJaggedDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("07b-make_jagged", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        circle = Circle(radius=1.2, color=BLUE).set_fill(BLUE, 0.3)   # 円は最初から滑らか
        circle.move_to(LEFT * 2.2 + DOWN * 0.6)
        jagged = Circle(radius=1.2, color=ORANGE).set_fill(ORANGE, 0.3)
        jagged.make_jagged()   # 滑らかなアンカーを角に戻す: 円が多角形になる
        jagged.move_to(RIGHT * 2.2 + DOWN * 0.6)
        cap1 = Text("Circle (smooth)", font_size=20, color=BLUE).next_to(circle, UP, buff=0.25)
        cap2 = Text("make_jagged()", font_size=20, color=ORANGE).next_to(jagged, UP, buff=0.25)
        win.play(Create(circle), FadeIn(cap1), run_time=1.2)   # まず円を見る
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # その後同じ半径の「ポリライン円」
        win.play(Wait(1.6))   # 比較するために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 5: pointwise_become_partial —— パスに沿って区間をトリミング ===
```

このコードの動作: 同じ半径の 2 つの円。右側のものが `make_jagged()` を呼び出すと、輪郭が多角形になります（点数は変わらず、セグメントは滑らかに遷移しなくなります）。これは、実際に多角形を再構築するのではなく、同じ点のセットに対してアンカーモードを切り替えていることを即座に示します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-jagged.mp4" controls width="560"></video>

> 注意: `make_jagged` 後もオブジェクトは依然として VMobject であり、塗りつぶし可能です。輪郭が曲線でなくなるだけです。曲線を復元するには、再度 `make_smooth()` を呼び出します。

### `VMobject.pointwise_become_partial`

```python
def pointwise_become_partial(self, vmobject: VMobject, a: float, b: float) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vmobject` | `VMobject` | required | ソースオブジェクト（そのパスが読み取られる） |
| `a` | `float` | required | 開始比率 0 から 1（パスに沿って） |
| `b` | `float` | required | 終了比率 0 から 1。`[0, 1]` はパス全体 |

#### サンプル: 4 つの四分弧 + パス全体

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartialDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("07b-pointwise_become_partial", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— 同じ円、[a, b] の区間を 1 つずつトリミング、4 回 ——
        spans = [(0.0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.0)]   # 「a / b」引数
        for i, (a, b) in enumerate(spans):
            src = Circle(radius=0.9, color=TEAL, stroke_width=6)   # ソースオブジェクト
            part = Circle(radius=0.9)   # トリミング結果を受け取るオブジェクト
            part.pointwise_become_partial(src, a, b)   # 「vmobject / a / b」引数
            part.set_stroke(TEAL, 6)
            part.move_to([-4.0 + i * 2.2, 1.2, 0])
            cap = Text("[%.2f, %.2f]" % (a, b), font_size=18, color=GREY_B).next_to(part, DOWN, buff=0.25)
            win.play(Create(part), FadeIn(cap), run_time=1.0)   # 4 つの四分弧

        # —— [0, 1] はパス全体（ソースオブジェクトと同じ長さ） ——
        src = Circle(radius=0.9, color=GOLD, stroke_width=6)
        whole = Circle(radius=0.9)
        whole.pointwise_become_partial(src, 0, 1)   # a=0, b=1: パス全体
        whole.set_stroke(GOLD, 6).move_to([-1.0, -1.4, 0])
        cap = Text("[0, 1] = whole path", font_size=18, color=GREY_B).next_to(whole, DOWN, buff=0.25)
        win.play(Create(whole), FadeIn(cap), run_time=1.0)
        win.play(Wait(1.6))   # 結果を確認するために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 6: get_stroke_width —— 現在のストローク幅を読み取る =======
```

このコードの動作: 同じ半径の円がソースとなり、4 つの「受け取りオブジェクト」がそれぞれ `pointwise_become_partial(src, a, b)` を呼び出すため、それぞれが四分弧のみを取得し、キャプションに自身の `[a, b]` が表示されます。最後の `[0, 1]` はパス全体を取得し、弧の長さはソースオブジェクトと同一です。これは `ShowPassingFlash` などの「区間のみを表示する」エフェクトの背後にあるメソッドです。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-partial.mp4" controls width="560"></video>

> 注意: `a > b` はエラーを発生させませんが、逆方向（空 / 後方）のパスになります。`a == b` は点に退化します。実際にスイープ効果を行う場合は、通常 `b - a` を固定し、そのウィンドウをスライドさせます。

### `VMobject.get_stroke_width`

```python
def get_stroke_width(self, background: bool = False) -> float:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `background` | `bool` | `False` | `False` は現在のストローク幅を読み取る。`True` は背景ストローク幅を読み取る（設定されたことがない場合は 0） |

`float` を返します。

#### サンプル: ストローク幅を読み取る → 変更する → 再度読み取る

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetWidthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("07b-get_stroke_width", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        ln = Line([-4.4, 1.0, 0], [-0.4, 1.0, 0], color=BLUE, stroke_width=4)   # 初期ストローク幅は 4
        info = Text("get_stroke_width() = %.1f" % ln.get_stroke_width(), font_size=24, color=WHITE)
        info.next_to(ln, DOWN, buff=0.4)
        win.play(Create(ln), FadeIn(info), run_time=1.0)   # 読み取り値は 4.0

        ln.set_stroke(width=14)   # ストローク幅を変更
        info.become(Text("after set_stroke(width=14) = %.1f" % ln.get_stroke_width(),
                         font_size=24, color=WHITE).next_to(ln, DOWN, buff=0.4))
        win.play(Create(ln), run_time=0.9)   # 線が太くなる
        win.play(FadeIn(info), run_time=0.8)   # 読み取り値が 14.0 になる

        # —— background=True: 「背景ストローク幅」を読み取る（既定で 0、設定されたことがない場合は 0） ——
        info2 = Text("get_stroke_width(background=True) = %.1f" % ln.get_stroke_width(background=True),
                     font_size=24, color=ORANGE).next_to(info, DOWN, buff=0.25)
        win.play(FadeIn(info2), run_time=0.9)   # 「background=True」引数
        win.play(Wait(1.6))   # 読み取り値を確認するために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 7: set_cap_style —— 3 つの線の端点スタイル ============
```

このコードの動作: まず `stroke_width=4` で線が描画され、`get_stroke_width()` の読み取り値がキャプションに表示されます（4.0）。次に `set_stroke(width=14)` で線が太くなり、同じ読み取り値が 14.0 になります。最後の行は `background=True` の読み取り値を示します。これは「背景ストローク」チャンネルで、このオブジェクトでは設定されたことがないため 0.0 です。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-strokewidth.mp4" controls width="560"></video>

> 注意: 読み取り値は構築時 / `set_stroke` で指定した値と正確に一致します（`scale()` では変化しません）。そのため、ストローク幅を補正するために使用する場合は、スケール係数を自分で掛ける必要があります。

### `VMobject.set_cap_style`

```python
def set_cap_style(self, cap_style: CapStyleType) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `cap_style` | `CapStyleType` | required | 線の端点スタイル。受け付けられる値は `CapStyleType.ROUND`（丸）/ `BUTT`（平ら、端点で正確に止まる）/ `SQUARE`（四角、各端からストローク幅の半分だけ延長）/ `AUTO`（ストロークの既定に従う） |

#### サンプル: 3 つの端点スタイル、太い線でのみ見える

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CapStyleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("07b-set_cap_style", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        from manim import CapStyleType   # 3 つの端点スタイルの列挙型
        styles = [("ROUND", CapStyleType.ROUND), ("BUTT", CapStyleType.BUTT),
                  ("SQUARE", CapStyleType.SQUARE)]   # 「cap_style」引数
        for i, (name, style) in enumerate(styles):
            ln = Line([-4.4, 1.4 - i * 1.5, 0], [-1.2, 1.4 - i * 1.5, 0],
                      color=TEAL, stroke_width=40)   # 太い線でのみ端点が見える
            ln.set_cap_style(style)   # 「cap_style=CapStyleType.%s」引数 % name
            cap = Text("CapStyleType.%s" % name, font_size=20, color=GREY_B).next_to(ln, RIGHT, buff=0.4)
            win.play(Create(ln), FadeIn(cap), run_time=1.0)   # 3 つの端点が順番に表示される
        win.play(Wait(1.6))   # 比較するために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 8: change_anchor_mode —— 2 つのモード、smooth / jagged ======
```

このコードの動作: 同じ長さと太さ（`stroke_width=40`）の 3 本の線が上から下に `ROUND` / `BUTT` / `SQUARE` に設定されます。丸キャップは両端で半円状に膨らみ、フラットキャップは端点で正確に止まり、四角キャップは各側からストローク幅の半分だけ延長されます（そのため最も長く見えます）。細い線ではこれら 3 つはほとんど区別できないため、示すには太い線が必要です。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-capstyle.mp4" controls width="560"></video>

> 注意: これは**ストローク**のプロパティであり、開いたパスの 2 つの端点にのみ影響します。閉じたパス（円、長方形）には端点がないため、設定しても目に見える違いはありません。

### `VMobject.change_anchor_mode`

```python
def change_anchor_mode(self, mode: Literal["jagged", "smooth"]) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mode` | `str` | required | `"smooth"`（滑らか）と `"jagged"`（角）の 2 つの値のみを受け付ける。これが `make_smooth`/`make_jagged` の背後にある切り替えスイッチ |

#### サンプル: 同じ頂点セットをスムーズモードとコーナーモードで

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AnchorModeDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("07b-change_anchor_mode", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        verts = [[-3.0, 0.8, 0], [-1.4, -0.8, 0], [0.2, 1.0, 0], [1.8, -0.6, 0]]
        smooth = Polygon(*verts, color=GREEN, stroke_width=5)
        smooth.change_anchor_mode("smooth")   # 「mode="smooth"」引数
        smooth.shift(UP * 0.9 + LEFT * 1.4)
        jagged = Polygon(*verts, color=ORANGE, stroke_width=5)
        jagged.change_anchor_mode("jagged")   # 「mode="jagged"」引数
        jagged.shift(DOWN * 1.2 + LEFT * 1.4)
        cap1 = Text('mode="smooth"', font_size=20, color=GREEN).next_to(smooth, RIGHT, buff=0.4)
        cap2 = Text('mode="jagged"', font_size=20, color=ORANGE).next_to(jagged, RIGHT, buff=0.4)
        win.play(Create(smooth), FadeIn(cap1), run_time=1.2)   # スムーズモード
        win.play(Create(jagged), FadeIn(cap2), run_time=1.2)   # コーナーモード
        win.play(Wait(1.6))   # 比較するために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 9: apply_function —— カスタム変形と about point ===
```

このコードの動作: 同じ頂点セットが 2 回描画され、1 つは `change_anchor_mode("smooth")`、もう 1 つは `"jagged"` で、2 つのモードが上下に並びます。緑のものは角が曲線になり、オレンジのものは硬い角を持ちます。`make_smooth()` / `make_jagged()` はこれら 2 つの値のラッパーにすぎません。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-anchor.mp4" controls width="560"></video>

> 注意: `mode` は 2 つの文字列 `"smooth"`/`"jagged"` のみを受け付けます（初期のドキュメントに書かれていた `"corners"` は誤りで、`ValueError` が発生します）。

### `VMobject.apply_function`（`about_point` / `about_edge` は上流では効果なし）

```python
def apply_function(self, function: MappingFunction, *, about_point: Point3DLike | None = None, about_edge: Vector3DLike | None = None) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `callable` | required | 点を受け取って新しい点を返す関数。**受け付ける** 任意の点ごとのマッピング（サンプルでは 4 つ: 波、スケール、スケール + 平行移動、y のみの圧縮） |
| `about_point` | `array-like \| None` | `None` | **期待しないでください**: ManimCE 0.21 の `apply_function` はこの引数を読み取りません。渡しても渡さなくても結果はまったく同じです（テストでは 4 つのバリアントすべてが同じ場所に中央配置される）。一方 RTM は参照点を中心に変形するため、**2 つのエンジンは異なる描画をします**。そのためサンプルでは示していません |
| `about_edge` | `array-like \| None` | `None` | 上記と同じ（上流でも無視される） |

#### サンプル: 4 つの点ごとのマッピング

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Square, Circle, Polygon, Line, Dot, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, PI,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ApplyFunctionDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("07b-apply_function", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— 点ごとの歪み: x を変える正弦波 ——
        wave = lambda p: p + 0.35 * np.sin(p[1] * PI) * RIGHT   # 「function」引数: 点ごとに x を変更
        a = Square(side_length=1.6, color=BLUE).set_fill(BLUE, 0.6).move_to([-3.6, 1.2, 0])
        a.apply_function(wave)   # 「function」引数
        cap1 = Text("apply_function(wave)", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.25)
        win.play(Create(a), FadeIn(cap1), run_time=1.0)   # 正方形が波状の端にねじれる

        # —— すべてを拡大: p * 1.5 ——
        b = Square(side_length=1.2, color=GREEN).set_fill(GREEN, 0.6).move_to([1.2, 1.2, 0])
        b.apply_function(lambda p: p * 1.5)   # 「function」引数: 均一なスケール
        cap2 = Text("function = p * 1.5", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.25)
        win.play(Create(b), FadeIn(cap2), run_time=1.0)   # 正方形全体が大きくなる

        # —— スケール + 平行移動: p * 0.8 + UP * 0.4 ——
        c = Square(side_length=1.2, color=RED).set_fill(RED, 0.6).move_to([1.2, -1.4, 0])
        c.apply_function(lambda p: p * 0.8 + UP * 0.4)   # 「function」引数: スケールして全体を上に移動
        cap3 = Text("function = p * 0.8 + UP*0.4", font_size=18, color=GREY_B).next_to(c, UP, buff=0.3)   #caption on top; the bottom belongs to the purple square
        win.play(Create(c), FadeIn(cap3), run_time=1.0)   # 縮小して上に移動

        # —— 1 つの座標のみ変更: y を圧縮 ——
        d = Square(side_length=1.2, color=PURPLE).set_fill(PURPLE, 0.6).move_to([4.2, -1.4, 0])
        d.apply_function(lambda p: p * [1.0, 0.5, 1.0])   # 「function」引数: y のみを圧縮
        cap4 = Text("function = p * [1, 0.5, 1]", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.25)
        win.play(Create(d), FadeIn(cap4), run_time=1.0)   # 正方形が圧縮される
        win.play(Wait(1.6))   # 比較するために待つ
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 4 つの正方形にそれぞれ 1 つの `function` が与えられます。

- 正弦波は垂直の端を波状にねじります。
- `p * 1.5` はすべてを拡大します。
- `p * 0.8 + UP * 0.4` は縮小して上に移動します。
- `p * [1, 0.5, 1]` は y のみを半分に圧縮します。

4 つすべてが新しい座標を点ごとに書き込むため、正方形は実際に変形します（オブジェクト全体の平行移動ではありません）。`function` は 3 つの数値 `[x, y, z]` を返す必要があります。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/07b-VMobject-Styles-Advanced-applyfunc.mp4" controls width="560"></video>

> 注意: `function` は**絶対座標**を受け取ります（オブジェクトの中心からの相対座標ではありません）。そのため `p * 1.5` はオブジェクトを原点から押し離します。その場でスケールするには `center + (p - center) * 1.5` を自分で書く必要があります（最初に `center` を計算して変数に保存します）。

---

関連: [VMobject スタイル (1)](07-VMobject-スタイル-1-塗り-ストローク-オブジェクト全体のスタイル.md) · [基本図形](01-基本図形-1-円弧-円-ドット.md) · [線と矢印](02-線と矢印-1-線分-破線-矢印.md)
