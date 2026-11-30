# ポリゴンと星 (2): 長方形と特殊なポリゴン

[ポリゴンと星 (1)](03-Polygons-and-Stars.md)の続き: 長方形ファミリー、角丸、切り抜き、凸包。各サンプルは関数の**塗りつぶし可能なパラメータ**を1つずつ変更し、比較のために1つの動画に連結しています。

## パラメータ

### `Rectangle`

```python
def __init__(self, color: ParsableManimColor = WHITE, height: float = 2.0, width: float = 4.0, grid_xstep: float | None = None, grid_ystep: float | None = None, mark_paths_closed: bool = True, close_new_points: bool = True, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | `ManimColor` | `WHITE` | 色。**任意の色を受け付けます**(`BLUE`、`"#33AADD"`、(r,g,b))。サンプルの1つ目の長方形で変更します |
| `height` | `float` | `2.0` | 高さ。**任意の正の数を受け付けます**。サンプルの2つ目の長方形では`height=1.6`を使用します |
| `width` | `float` | `4.0` | 幅。**任意の正の数を受け付けます**。サンプルの2つ目の長方形では`width=2.4`を使用します |
| `grid_xstep` | `float \| None` | `None` | **変更しないでください**: 値を入れると長方形の内部にグリッド線のサブモブジェクトのグループがぶら下がります(`submobjects`にレイヤーが追加され、その後`set_color` / `MoveToTarget` / `Create`の動作が純粋な長方形と異なります)。「グリッド付き長方形」を得るより制御しやすい方法は`VGroup(rectangle, hand-drawn lines)`です。サンプルの3つ目の長方形では効果を示すためだけに値を入れています |
| `grid_ystep` | `float \| None` | `None` | **変更しないでください**: 上記と同じ |
| `mark_paths_closed` | `bool` | `True` | **変更しないでください**: パスが閉じているかどうかのフラグ。変更すると塗りの判定に影響します |
| `close_new_points` | `bool` | `True` | **変更しないでください**: 新しい点を自動的に閉じるかどうか |

#### サンプル: 色 / 幅と高さ / 内部グリッドの追加を変更

3つの長方形を並べます: 既定の4×2、明示的な`width` / `height`、そして`grid_xstep` / `grid_ystep`による内部グリッド。パラメータの値は各キャプションに表示されます。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RectangleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("03b-Rectangle", font_size=28, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— 既定の4x2 ——
        r1 = Rectangle(color=BLUE)   # colorパラメータ: 既定はWHITE
        r1.move_to([-4.4, 1.4, 0])   # 既定ではwidth=4.0 / height=2.0
        cap1 = Text("Rectangle()  4x2", font_size=19, color=GREY_B).move_to([-4.4, 0.1, 0])
        win.play(Create(r1), FadeIn(cap1), run_time=0.6)   # 既定の長方形+キャプションを描画

        # —— width / heightを明示的に指定 ——
        r2 = Rectangle(width=2.4, height=1.6, color=GREEN)   # "width / height"パラメータ
        r2.move_to([0, 1.4, 0])   # 細く短い
        cap2 = Text("width=2.4 height=1.6", font_size=19, color=GREY_B).move_to([0, 0.1, 0])
        win.play(Create(r2), FadeIn(cap2), run_time=0.6)   # カスタムサイズ+キャプションを描画

        # —— grid_xstep / grid_ystep: 長方形の内部にグリッドを描画 ——
        r3 = Rectangle(width=3.2, height=1.8, color=ORANGE,
                       grid_xstep=0.8, grid_ystep=0.6)   # "grid_xstep / grid_ystep"パラメータ
        r3.move_to([4.4, 1.4, 0])   # 内部が小さなセルに区切られる
        cap3 = Text("grid_xstep=0.8 grid_ystep=0.6", font_size=19, color=GREY_B).move_to([4.4, 0.1, 0])
        win.play(Create(r3), FadeIn(cap3), run_time=0.6)   # グリッド付き長方形+キャプションを描画
        win.play(Wait(0.4))   # 結果を確認するため待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2: Square —— side_lengthは読み書き可能 ============
```

このコードの動作: 3つの長方形すべてが`Create`で描画され、それぞれパラメータ値を示すキャプション行が付きます。1つ目は`color`のみを使用し(サイズは既定の4×2)、2つ目は`width` / `height`を明示的に2.4/1.6に変更するので、「幅と高さが正確にこの2つの数値である」ことが一目で分かります。3つ目は`grid_xstep=0.8`と`grid_ystep=0.6`の両方を指定するので、長方形の内部にグリッドサブモブジェクトの追加レイヤーが生まれます(これが、表がこれらの変更を非推奨としている理由でもあります)。`mark_paths_closed` / `close_new_points`は既定値のままです。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rectangle.mp4" controls width="560"></video>

> 注意: `width` / `height`は構築時のサイズにすぎません。後からサイズを変更するには`scale()` / `stretch()`を使用します。`grid_*step`だけが長方形の内部にサブモブジェクトをぶら下げ、`get_vertices()`、`Create`、`set_color`もすべてそれらのグリッド線に対して作用します。

### `Square`

```python
def __init__(self, side_length: float = 2.0, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `side_length` | `float` | `2.0` | 辺の長さ。構築時に任意の正の数を渡せます。**読み書き可能な属性でもあります** — 構築後に`sq.side_length = 2.6`と書くと、その場で(オブジェクトを再構築せずに`scale()`を通じて)新しい辺の長さに形状が再スケールされます。サンプルでは両方を示します |

#### サンプル: 構築時に`side_length`を渡す / 後から`side_length`を変更する

1つ目は既定の2.0、2つ目は構築時に1.2が与えられ、3つ目は描画後に直接`side_length = 2.6`を書き込みます。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SquareDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("03b-Square", font_size=28, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        sq1 = Square(color=BLUE, fill_opacity=0.5)   # 既定のside_length=2.0
        sq1.move_to([-3.6, 0.4, 0])
        cap1 = Text("Square()  2.0", font_size=19, color=GREY_B).move_to([-3.6, -1.5, 0])
        win.play(Create(sq1), FadeIn(cap1), run_time=0.6)   # 既定の正方形+キャプションを描画

        sq2 = Square(side_length=1.2, color=TEAL, fill_opacity=0.5)   # "side_length"パラメータ
        sq2.move_to([0, 0.4, 0])
        cap2 = Text("side_length=1.2", font_size=19, color=GREY_B).move_to([0, -1.5, 0])
        win.play(Create(sq2), FadeIn(cap2), run_time=0.6)   # 小さな正方形+キャプションを描画

        # —— side_lengthは読み書き可能な属性: 代入するとその場で形状が変わる ——
        sq3 = Square(color=PURPLE, fill_opacity=0.5)
        sq3.move_to([4.0, 0.4, 0])
        cap3 = Text("sq.side_length = 2.6", font_size=19, color=GREY_B).move_to([4.0, -1.5, 0])
        win.play(Create(sq3), FadeIn(cap3), run_time=0.6)   # 最初に既定のサイズで描画
        sq3.side_length = 2.6   # 既定は2.0; 代入すると形状がすぐに変わる(再構築なし)
        win.play(Wait(0.5))   # 代入後に待機して変化を確認
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル3: RoundedRectangle —— 角の半径(単一 / 4つの異なる値) ==
```

このコードの動作: 最初の2つの正方形は`side_length`のみが異なり(既定の2.0と1.2)、並べて見ると辺の長さが正確にその数値であることが分かります。3つ目は最初に既定のサイズで描画され、描画後に`sq3.side_length = 2.6`が書き込まれます — 動画ではその場で大きくなります。セッターは内部的に`scale()`を「値 / 現在の辺長」の比率で行うためです。したがって「構築時に与える」方法と「後から変更する」方法の両方が1つの動画で明確に確認できます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-square.mp4" controls width="560"></video>

> 注意: `side_length`は**隣接する2点間の実際の距離**を読み取るため、3D回転後も正しい値を保ちます。書き込みは`scale(新しい値 / 古い値)`と同等なので、塗りとストロークの幅も比例してスケールされます。

### `RoundedRectangle`

```python
def __init__(self, corner_radius: float | list[float] = 0.5, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `corner_radius` | `float \| list[float]` | `0.5` | 角の半径。**単一の数値**(4隅すべて同じ半径)または長さ4のリスト(左上 → 右上 → 右下 → 左下の順、各隅に1つずつ)を受け付けます。サンプルでは両方を示します |
| `width` / `height` | `float` | `4.0` / `2.0` | `Rectangle`から継承。サンプルでは明示的に3.4×1.6を指定します |

#### サンプル: 単一の半径 / 隅ごとに異なる半径

上は`corner_radius=0.5`(4隅すべて同じ)、下は`corner_radius=[0.05, 0.35, 0.65, 1.0]`(左上から左下に向かって徐々に丸くなる)です。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RoundedDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("03b-RoundedRectangle", font_size=28, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        rr1 = RoundedRectangle(corner_radius=0.5, width=3.4, height=1.6,
                               color=TEAL, fill_opacity=0.5)   # "corner_radius=0.5"パラメータ
        rr1.move_to([0, 1.3, 0])
        cap1 = Text("RoundedRectangle(corner_radius=0.5)", font_size=19, color=GREY_B).move_to([0, 0.2, 0])
        win.play(Create(rr1), FadeIn(cap1), run_time=0.6)   # 4隅すべて同じ半径+キャプション

        rr2 = RoundedRectangle(corner_radius=[0.05, 0.35, 0.65, 1.0],
                               width=3.4, height=1.6,
                               color=PURPLE, fill_opacity=0.5)   # "corner_radius=[4つの値]"パラメータ
        rr2.move_to([0, -1.6, 0])
        cap2 = Text("corner_radius=[0.05, 0.35, 0.65, 1.0]", font_size=19, color=GREY_B).move_to([0, -2.7, 0])
        win.play(Create(rr2), FadeIn(cap2), run_time=0.6)   # 各隅に異なる半径+キャプション
        win.play(Wait(0.4))   # 結果を確認するため待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル4: Cutout —— メイン形状から穴をくり抜く ==============
```

このコードの動作: 同じ3.4×1.6の2つの角丸長方形で、唯一の違いは`corner_radius`の書き方です。上は単一の0.5が与えられ、4隅すべてが同じ半径で丸くなります。下は4要素のリストが与えられ、角が0.05から1.0へと徐々に丸くなり、リストの順序が左上 → 右上 → 右下 → 左下であることが一目で分かります。

角丸は実際の円弧です(面取りではなくベジェテッセレーションで構築されます)。`Rectangle(..., corner_radius=0.3)`という書き方もこのクラスに変換されます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-rounded.mp4" controls width="560"></video>

> 注意: 半径が幅の半分 / 高さの半分より大きい場合、隣接する2つの角の円弧が互いに食い込み、形状は「カプセル」に退化します。4隅の違いをはっきり見るには、`width` / `height`を大きくしてもう一度試してください。

### `Cutout`

```python
def __init__(self, main_shape: VMobject, *mobjects: VMobject, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `main_shape` | `VMobject` | 必須 | メイン形状。**任意の`VMobject`を受け付けます**。サンプルでは塗りつぶした長方形を渡します |
| `*mobjects` | `VMobject...` | 必須 | 切り抜く形状。**任意の数を受け付けます**。サンプルでは丸い穴+三角形の穴を切り抜きます |

#### サンプル: 丸い穴+三角形の穴

メインの長方形を最初に描画し、その後`Cutout(main, Circle, Triangle)`に置き換えます — 3つの形状はそれぞれ独自の色 / ストロークを保ちます(穴にはストロークのみが与えられます)。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CutoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("03b-Cutout", font_size=28, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        main = Rectangle(width=5.0, height=2.6, color=TEAL,
                         fill_opacity=0.9).move_to([-2.4, -0.4, 0])   # メイン形状(塗り付き)
        # "main_shape / *mobjects"パラメータ: この後のすべての形状がメイン形状から切り抜かれる
        cut = Cutout(main,
                     Circle(radius=0.55, color=WHITE).move_to([-4.0, -0.4, 0]),   # 丸い穴を切り抜く
                     Triangle(color=WHITE).scale(0.7).move_to([-1.2, -0.4, 0]))   # 三角形の穴も切り抜く
        cap = Text("Cutout(main, Circle, Triangle)", font_size=19, color=GREY_B).move_to([-2.4, -2.1, 0])
        win.play(Create(main), run_time=0.5)   # 最初にメイン形状を描画
        win.play(Create(cut), FadeIn(cap), run_time=0.8)   # 穴あき形状+キャプションに置き換え
        win.play(Wait(0.4))   # 結果を確認するため待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル5: ConvexHull —— 点集合の凸包 =======
```

このコードの動作: 塗りつぶしたメインの長方形を最初に描画し、2番目のステップ`Create(cut)`で`Cutout(main, circle, triangle)`に置き換えます — `main_shape`がメイン形状で、それに続くすべての形状が**逆サブパス**として同じ塗りにマージされます。動画では、置き換え後に長方形の内部に円と三角形の2組のストロークが現れるのが分かります。`*mobjects`の数に制限はなく、サンプルでは2つを与えています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-cutout.mp4" controls width="560"></video>

> 注意: 穴が「くり抜かれる」かどうかは、塗りのルールのみで決まり、「形状がどこに配置されているか」では決まりません — 穴の形状にストロークのみが与えられている場合(`fill_opacity=0`)、メイン形状の塗りが穴の内部を覆い、「円が描かれた」ようにしか見えません。穴が実際に背景を見せるようにするには、穴の`fill_opacity`もオンにするか、全体を`Difference`に切り替えてください([ブール演算](05-Boolean-Operations.md)を参照)。

### `ConvexHull`

```python
def __init__(self, *points: Point3DLike, tolerance: float = 1e-05, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*points` | `array-like...` | 必須 | 入力点集合。**任意の数の点を受け付けます**(リスト、配列、`Dot`を混在させられます)。点の順序は関係なく、内部の点は破棄されます |
| `tolerance` | `float` | `1e-05` | **変更しないでください**: 共線性テストの許容値。大きくするとほぼ共線の点を1つの辺として扱う場合があります |

#### サンプル: 7つの散らばった点の凸包

最初に7つの点を黄色いドットとして描画し、その上に`ConvexHull(*pts)`(緑、半透明)による最小凸多角形を重ねます。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Rectangle, Square, RoundedRectangle, Cutout, ConvexHull, Circle,
    Triangle, Dot, VGroup, Text,
    BLUE, GREEN, TEAL, PURPLE, ORANGE, YELLOW, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ConvexHullDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("03b-ConvexHull", font_size=28, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        pts = [[-4.6, -1.2, 0], [-3.2, 1.4, 0], [-1.6, 0.2, 0], [-2.2, -1.6, 0],
               [-0.6, 1.0, 0], [0.4, -0.8, 0], [-1.0, 1.8, 0]]   # 7つの不規則な点
        dots = VGroup(*[Dot(p, radius=0.07, color=YELLOW) for p in pts])   # 最初に点を描画
        hull = ConvexHull(*pts, color=GREEN, fill_opacity=0.4)   # "*points / tolerance"パラメータ
        cap = Text("ConvexHull(*points, tolerance=1e-05)", font_size=19, color=GREY_B).move_to([-2.2, -2.7, 0])
        win.play(FadeIn(dots), run_time=0.5)   # 散らばった点
        win.play(FadeIn(hull), FadeIn(cap), run_time=0.8)   # 凸包+キャプション
        win.play(Wait(0.4))   # 結果を確認するため待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `pts`は7つの不規則に散らばった点です。`FadeIn(dots)`で最初に点を描画し、次に`FadeIn(hull)`で`ConvexHull(*pts)`を重ねます — 緑の多角形がすべての点を正確に包みます: 外側の5つの点が頂点になり、中央の2つは内部に取り込まれて破棄されます。点集合の順序は関係なく、`tolerance`は既定値のままです。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/03b-Rectangles-and-Special-Polygons-convexhull.mp4" controls width="560"></video>

> 注意: 少なくとも3つの点を与えてください。それより少ないと線分 / 点に退化します。`tolerance`は共線性の許容値なので、点の数が非常に多く手動で確認した場合を除き、触れないでください。

---

関連: [ポリゴンと星 (1)](03-Polygons-and-Stars.md) · [ブール演算](05-Boolean-Operations.md) · [VMobjectスタイル](07-VMobject-Styles.md)