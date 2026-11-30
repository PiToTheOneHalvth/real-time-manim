# ブール演算

これらのクラスは `mobject/geometry/boolean_ops.py` で定義されており、入力も出力も `VMobject` です。図形のパスは閉じていて塗り可能である必要があります。

4つの関数それぞれにサンプルが1つあり、各サンプルは「入力図形 → 結果」を左右に並べて描き、途中でスタイル `**kwargs` を一度変更します。

> **結果は新しいオブジェクトです**: 4つの関数はすべて**完全に新しい** `VMobject` を返します。つまり、和集合 / 差集合 / 共通部分 / 対称差の輪郭です。渡した元のオブジェクトは変更されません。各サンプルでは、比較のために元の `a`/`b` をそのまま画面に戻しています。
>
> スタイル `**kwargs`（`color`、`stroke_width`、`.set_fill(...)` など）は戻り値に直接作用します。

## 引数

### `Union`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | 必須 | 結合に参加する図形（最低2つ）。サンプルでは2図形と3図形の両方の場合を示す |
| `**kwargs` | — | — | 結果の `VMobject` に渡すスタイル。サンプルでは `color=GOLD, stroke_width=6` と `.set_fill(GOLD, 0.85)` を使用 |

Union（和集合）: 複数の図形を1つの輪郭に結合し、重なった部分は1層だけを保持します。

#### サンプル: 2図形 / 3図形 / スタイル kwargs / 元の図形は変更されない

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class UnionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("05-Union", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く

        # —— 2つの図形の和集合: 重なり部分は輪郭線が1層だけになる ——
        a = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.55 + UP * 1.2)
        b = Square(side_length=1.5, color=RED).shift(RIGHT * 0.55 + UP * 1.2)
        src = inputs(a, b).move_to([-4.4, 1.2, 0])
        merged = Union(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.2, 0])   # "*vmobjects"引数
        win.play(FadeIn(src), FadeIn(Text("a + b", font_size=18, color=GREY_B).next_to(src, DOWN, buff=0.25)), run_time=0.5)
        win.play(FadeIn(merged), FadeIn(Text("Union(a, b, color=GREEN)", font_size=18, color=GREY_B).next_to(merged, DOWN, buff=0.25)), run_time=0.6)

        # —— 3つの図形の和集合: それでも輪郭は1つだけ ——
        c = Circle(radius=0.7, color=TEAL).move_to([2.2, 1.9, 0])
        d = Square(side_length=1.1, color=ORANGE).move_to([3.3, 0.9, 0])
        e = Triangle(color=PURPLE).scale(0.65).move_to([2.0, 0.7, 0])
        three = Union(c, d, e).set_fill(PURPLE, 0.35).move_to([2.7, 1.2, 0])
        win.play(FadeIn(three), FadeIn(Text("Union(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=0.6)

        # —— スタイルkwargs: 和集合も通常のVMobject ——
        a2 = Circle(radius=0.9, color=BLUE).shift(LEFT * 0.5 + DOWN * 1.6)
        b2 = Square(side_length=1.4, color=RED).shift(RIGHT * 0.5 + DOWN * 1.6)
        src2 = inputs(a2, b2).move_to([-4.4, -1.7, 0])
        styled = Union(a2, b2, color=GOLD, stroke_width=6).set_fill(GOLD, 0.85).move_to([-1.0, -1.7, 0])   # "**kwargs"引数
        win.play(FadeIn(src2), run_time=0.4)
        win.play(FadeIn(styled), FadeIn(Text("color=GOLD stroke_width=6 fill=0.85", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=0.6)

        # —— 元の図形は影響を受けない: 比較のために a / b を元のまま戻す ——
        originals = VGroup(a.copy(), b.copy()).move_to([2.7, -1.7, 0])
        win.play(FadeIn(originals), FadeIn(Text("originals a / b unchanged", font_size=18, color=GREY_B).next_to(originals, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル 2: Difference —— 差集合 ===============================
```

このコードの動作: 画面上に4つの比較ブロックが配置されます。

- 左上では、まず参加する円と正方形が（比較のために薄い塗りで）配置され、右側には `Union(a, b, color=GREEN)` の結果が表示されます。
- 次に `Union(c, d, e)` が3つの図形に適用され、結果は依然として外側の輪郭が1つだけです。
- 左下では `color=GOLD, stroke_width=6` と `.set_fill(GOLD, 0.85)` の両方を適用し、戻り値が通常の `VMobject` であることを示します。
- 最後に元の `a`/`b` が画面に戻され、それらの形状は完全に変更されていません。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-union.mp4" controls width="560"></video>

> 注意:
>
> - 参加する図形は**閉じている**必要があります。`Circle`/`Square`/`Polygon` はすべて機能します。`Line` のような閉じていないオブジェクトでは結果は信頼できません。
> - 和集合の輪郭パスの数は「見える境界」の数に等しいため、単純な図形の「重ね合わせ」ではありません。

### `Difference`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `subject` | `VMobject` | 必須 | 差し引かれる側の主図形 |
| `clip` | `VMobject` | 必須 | 差し引くために使用する図形（主図形から切り取る） |
| `**kwargs` | — | — | 結果のスタイル。サンプルでは `color=PURPLE, stroke_width=6` を使用 |

Difference（差集合）: `subject` から `clip` と重なる部分を差し引きます。**減算には方向がある**ため、2つの引数を入れ替えると異なる結果になります。

#### サンプル: 円マイナス正方形 / 正方形マイナス円 / スタイル kwargs / 穴を開けてリングを作る

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DifferenceDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("05-Difference", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く

        # —— subject から clip を引く: 正方形が円から一部を食いちぎる ——
        subj = Circle(radius=1.0, color=BLUE).move_to([-4.4, 1.3, 0])
        clip = Square(side_length=1.4, color=RED).move_to([-3.8, 0.9, 0])
        diff = Difference(subj, clip, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.0, 1.3, 0])   # "subject / clip"引数
        win.play(FadeIn(inputs(subj, clip)), FadeIn(diff),
                 FadeIn(Text("Difference(circle, square)", font_size=18, color=GREY_B).next_to(diff, DOWN, buff=0.25)), run_time=0.7)

        # —— 入れ替え: 正方形マイナス円（減算には方向がある） ——
        subj2 = Square(side_length=1.6, color=ORANGE).move_to([2.2, 1.3, 0])
        clip2 = Circle(radius=0.85, color=TEAL).move_to([2.9, 1.3, 0])
        diff2 = Difference(subj2, clip2, color=ORANGE).set_fill(ORANGE, 0.5).move_to([4.7, 1.3, 0])
        win.play(FadeIn(inputs(subj2, clip2)), FadeIn(diff2),
                 FadeIn(Text("Difference(square, circle)", font_size=18, color=GREY_B).next_to(diff2, DOWN, buff=0.25)), run_time=0.7)

        # —— スタイルkwargs ——
        subj3 = Circle(radius=0.95, color=PURPLE).move_to([-4.4, -1.7, 0])
        clip3 = Triangle(color=GOLD).scale(0.9).move_to([-3.9, -1.9, 0])
        diff3 = Difference(subj3, clip3, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.0, -1.7, 0])   # "**kwargs"引数
        win.play(FadeIn(inputs(subj3, clip3)), FadeIn(diff3),
                 FadeIn(Text("color=PURPLE stroke_width=6 fill=0.8", font_size=18, color=GREY_B).next_to(diff3, DOWN, buff=0.25)), run_time=0.7)

        # —— 切り抜き: clip が subject の完全に内側にある場合、結果は「穴」になる ——
        ring = Difference(Circle(radius=0.95, color=RED).move_to([2.7, -1.7, 0]),
                          Circle(radius=0.5, color=RED).move_to([2.7, -1.7, 0]),
                          color=RED).set_fill(RED, 0.7)   # 内側の円が空のまま = リング
        win.play(FadeIn(ring), FadeIn(Text("cut out inside (ring)", font_size=18, color=GREY_B).next_to(ring, DOWN, buff=0.25)), run_time=0.7)
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル 3: Intersection —— 共通部分 ===========================
```

このコードの動作: 4つのサンプルが差集合の要点を順に示します。

- 1つ目は「正方形が円から一部を食いちぎる」です。
- 2つ目は引数を入れ替え（正方形マイナス円）、結果の形状が明らかに異なるため、順序が重要であることを示します。
- 3つ目は `color`/`stroke_width`/`.set_fill` を適用します。
- 4つ目は `clip` を `subject` の完全に内側に置き、内側の円の大きさの穴を開けます。これにより正確にリングが描かれます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-difference.mp4" controls width="560"></video>

> 注意:
>
> - `Difference` は単一のブール減算を実行し、自動的に「リングに穴を開ける」わけではありません。リングは「内側の円が完全に切り取られる」自然な結果です。
> - 複数の穴を開けるには、繰り返し減算するか、対称差には `Exclusion` に切り替えてください。

### `Intersection`

```python
def __init__(self, *vmobjects: VMobject, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*vmobjects` | `VMobject...` | 必須 | 共通部分に参加する図形（最低2つ）。サンプルでは2つと3つを使用 |
| `**kwargs` | — | — | 結果のスタイル。サンプルでは `color=ORANGE, stroke_width=6` を使用 |

Intersection（共通部分）: すべての図形が重なる共通領域だけを保持します。

#### サンプル: 2つの円 / 3つの円 / スタイル kwargs / 完全に離れた空の結果

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntersectionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("05-Intersection", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く

        # —— 2つの図形: 共通領域だけを保持 ——
        a = Circle(radius=0.9, color=BLUE).move_to([-4.6, 1.2, 0])
        b = Circle(radius=0.9, color=RED).move_to([-3.4, 1.2, 0])
        inter = Intersection(a, b, color=YELLOW).set_fill(YELLOW, 0.8).move_to([-1.4, 1.2, 0])   # "*vmobjects"引数
        win.play(FadeIn(inputs(a, b)), FadeIn(inter),
                 FadeIn(Text("Intersection(a, b)", font_size=18, color=GREY_B).next_to(inter, DOWN, buff=0.25)), run_time=0.7)

        # —— 3つの図形: 共通領域はより小さい ——
        c = Circle(radius=0.85, color=TEAL).move_to([2.1, 1.4, 0])
        d = Circle(radius=0.85, color=GREEN).move_to([3.3, 1.4, 0])
        e = Circle(radius=0.85, color=PURPLE).move_to([2.7, 0.4, 0])
        three = Intersection(c, d, e, color=WHITE).set_fill(WHITE, 0.8).move_to([2.7, 1.3, 0])
        win.play(FadeIn(three), FadeIn(Text("Intersection(c, d, e)", font_size=18, color=GREY_B).next_to(three, DOWN, buff=0.25)), run_time=0.7)

        # —— スタイルkwargs ——
        a2 = Square(side_length=1.5, color=BLUE).move_to([-4.6, -1.8, 0])
        b2 = Circle(radius=0.95, color=RED).move_to([-3.9, -1.4, 0])
        styled = Intersection(a2, b2, color=ORANGE, stroke_width=6).set_fill(ORANGE, 0.9).move_to([-1.4, -1.8, 0])   # "**kwargs"引数
        win.play(FadeIn(inputs(a2, b2)), FadeIn(styled),
                 FadeIn(Text("color=ORANGE stroke_width=6", font_size=18, color=GREY_B).next_to(styled, DOWN, buff=0.25)), run_time=0.7)

        # —— 重なりがない場合、共通部分は空: 小さなヒントを与える（空の結果は何も描かない） ——
        far = Intersection(Circle(radius=0.6, color=GOLD).move_to([2.0, -1.8, 0]),
                           Circle(radius=0.6, color=GOLD).move_to([4.4, -1.8, 0]), color=GOLD)
        win.play(FadeIn(Text("fully separated -> empty result", font_size=18, color=GREY_B).move_to([3.2, -2.6, 0])), run_time=0.5)
        win.play(FadeIn(far.set_fill(GOLD, 0.8)), run_time=0.5)
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル 4: Exclusion —— 対称差 ======================
```

このコードの動作: 4つのサンプルがそれぞれ1つのケースを描きます。

- 左側の2つの円は中央に「レンズ」領域を生み出します。
- 右上の3つの円は交差され、共通領域はより小さくなります。
- 左下は正方形と円に切り替えてスタイルを適用します。
- 右下は2つの円を完全に離して配置します。共通部分には何もないため、説明の1行だけが画面に残ります。つまり、画面に新しい図形が見えないのは**正常な結果**であり、レンダリングの失敗ではありません。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-intersection.mp4" controls width="560"></video>

> 注意:
>
> - 図形がまったく交差しない場合、結果は空のオブジェクトです。それでも `VMobject` を返しますが、可視の点がありません。
> - アニメーションを書くときは、`Create`/`Write` を実行してから「何もない」ことを発見しないように、まず2つの図形が本当に重なっているか確認してください。

### `Exclusion`

```python
def __init__(self, subject: VMobject, clip: VMobject, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `subject` | `VMobject` | 必須 | 主図形 |
| `clip` | `VMobject` | 必須 | 主図形と対称差を取る図形 |
| `**kwargs` | — | — | 結果のスタイル。サンプルでは `color=PURPLE, stroke_width=6` を使用 |

対称差（XOR）: `subject` と `clip` の**重ならない**部分を保持し、重なり部分を切り取ります。

#### サンプル: 円と正方形 / 円と円（2つの三日月） / スタイル kwargs

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Union, Difference, Intersection, Exclusion,
    Circle, Square, Triangle, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ExclusionDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("05-Exclusion", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く

        # —— 円と正方形: 重ならない部分だけを保持（重なり部分を切り取る） ——
        a = Circle(radius=0.95, color=BLUE).move_to([-4.5, 1.2, 0])
        b = Square(side_length=1.5, color=RED).move_to([-3.7, 1.2, 0])
        ex = Exclusion(a, b, color=GREEN).set_fill(GREEN, 0.5).move_to([-1.3, 1.2, 0])   # "subject / clip"引数
        win.play(FadeIn(inputs(a, b)), FadeIn(ex),
                 FadeIn(Text("Exclusion(circle, square)", font_size=18, color=GREY_B).next_to(ex, DOWN, buff=0.25)), run_time=0.7)

        # —— 2つの円: 2つの三日月（XOR）が得られる ——
        c = Circle(radius=0.85, color=ORANGE).move_to([2.2, 1.2, 0])
        d = Circle(radius=0.85, color=TEAL).move_to([3.2, 1.2, 0])
        ex2 = Exclusion(c, d, color=YELLOW).set_fill(YELLOW, 0.7).move_to([4.6, 1.2, 0])
        win.play(FadeIn(inputs(c, d)), FadeIn(ex2),
                 FadeIn(Text("Exclusion(circle, circle) = two crescents", font_size=18, color=GREY_B).next_to(ex2, DOWN, buff=0.25)), run_time=0.7)

        # —— スタイルkwargs ——
        a2 = Circle(radius=0.9, color=PURPLE).move_to([-4.5, -1.7, 0])
        b2 = Triangle(color=GOLD).scale(0.95).move_to([-3.6, -1.8, 0])
        ex3 = Exclusion(a2, b2, color=PURPLE, stroke_width=6).set_fill(PURPLE, 0.8).move_to([-1.3, -1.7, 0])   # "**kwargs"引数
        win.play(FadeIn(inputs(a2, b2)), FadeIn(ex3),
                 FadeIn(Text("color=PURPLE stroke_width=6", font_size=18, color=GREY_B).next_to(ex3, DOWN, buff=0.25)), run_time=0.7)
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 3つのサンプルです。

- 1つ目は円と正方形の対称差を取り、重なり領域が切り取られます。
- 2つ目は交差する2つの円の対称差を取り、左右に2つの三日月が得られます。これが実際のXORの見え方です。
- 3つ目は `color`/`stroke_width`/`.set_fill` を適用し、戻り値が他の3つの関数と同様に通常の `VMobject` であることを示します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/05-Boolean-Operations-exclusion.mp4" controls width="560"></video>

> 注意: `Exclusion(a, b)` と `Union(a, b)` は正確に補完関係にあります。一方は重ならない部分だけを保持し、もう一方は和集合の輪郭だけを保持します。
>
> このペアは「切り抜きハイライト」によく一緒に使われます。最初に `Union` を描き、その上に `Exclusion` を重ねると、視覚的に「全体の輪郭 + 共通部分が切り抜かれた」状態になります。

---

関連: [多角形と星](03-Polygons-and-Stars.md) · [長方形と特殊な多角形](03b-Rectangles-and-Special-Polygons.md) · [VMobject スタイル](07-VMobject-Styles.md)