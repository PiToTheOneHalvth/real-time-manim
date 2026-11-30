# 拡大縮小、回転、伸縮

オブジェクトを一様に拡大縮小し、回転し、ミラー反転し、1次元方向に伸縮します。以下のすべてのメソッドは `self` を返し、チェーンできます。

## 引数

### scale

```python
def scale(scale_factor: float, *, about_point: Point3DLike | None = None,
          about_edge: Vector3DLike | None = None) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `scale_factor` | `float` | — | スケーリング係数。**受け付ける** `0<\|a\|<1` で縮小、`>1` で拡大、**負の値は反転**します。 |
| `about_point` | point または `None`（キーワード） | `None` | どの点を中心に拡大縮小するか。`None` は自身の中心を使用します。 |
| `about_edge` | vector または `None`（キーワード） | `None` | どの辺を基準に拡大縮小するか（例：`DOWN` は下辺を固定します）。 |

> **戻り値**: `self`。`about_point` / `about_edge` は**キーワードで渡す必要があります**。両方指定された場合は `about_point` が優先されます。

#### サンプル: `scale` の3つの基準点

青い正方形は、まず自身の中心を基準に1.6倍に拡大され、次に赤い点を基準に縮小され（その点は動きません）、最後に下辺を基準に拡大されます（下辺は固定されたままです）。

```python
from real_time_manim import Scene, Square, Dot, \
    BLUE, RED, UP, DOWN, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ScaleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というManimシーンを"win"というRTMウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.6, fill_opacity=0.5)   # 青い正方形
        anchor = Dot(color=RED, radius=0.08).move_to(RIGHT * 2.5)   # スケーリング基準点のマーカー
        self.add(sq, anchor)   # シーンに追加
        win.play(sq.animate.scale(1.6), run_time=0.6)   # デフォルトでは自身の中心を基準に拡大
        win.play(sq.animate.scale(0.6, about_point=RIGHT * 2.5), run_time=0.6)   # 赤い点を基準にスケール：点の位置は変わらない
        win.play(sq.animate.scale(1.8, about_edge=DOWN), run_time=0.6)   # 下辺を基準にスケール：下辺は固定される
        win.play(Wait(0.4))   # 0.4秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 青い正方形が3段階でスケールされ、赤い点は「基準点」の視覚的マーカーです。

- 最初のステップでは引数を追加せず、**自身の中心**を基準に1.6倍に拡大します。
- 2番目の `about_point=RIGHT * 2.5` では、赤い点を基準に0.6倍に縮小します。点は動かず、正方形はその点に向かって縮みます。
- 3番目の `about_edge=DOWN` では、下辺を基準に1.8倍に拡大するため、下辺は固定されたまま正方形が上向きに成長します。

3つの基準点の違いは画面上で明らかです。

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-scale.mp4" controls width="560"></video>

> 注意: 負の `scale_factor` は「スケール＋反転」を行い、実質的に負方向へのスケーリングになります。単に反転したい場合は通常 `flip` の方が直接的です。`scale` は純粋な幾何変換なので、ストローク幅は**太くなりません**（線幅もスケールするには `scale_stroke` などを使用するか、後で `stroke_width` を調整してください）。

### rotate / rotate_about_origin

```python
def rotate(angle: float, axis: Vector3DLike = OUT, *,
           about_point: Point3DLike | None = None,
           about_edge: Vector3DLike | None = None,
           **kwargs: Any) -> Self
def rotate_about_origin(angle: float, axis: Vector3DLike = OUT) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `angle` | `float` | — | ラジアン。**受け付ける** `PI / 2`, `90 * DEGREES`（両者は等価）です。 |
| `axis` | vector | `OUT` | 回転軸の方向。平面内の2D回転ではデフォルトの `OUT` を使用し、**3D回転**の場合のみ軸を変更します。 |
| `about_point` | point または `None`（キーワード） | `None` | どの点を中心に回転するか。`None` は自身の中心を使用します。 |
| `about_edge` | vector または `None`（キーワード） | `None` | どの辺を基準に回転するか。 |
| `**kwargs` | `Any` | — | 基底の `Mobject.rotate` はこれらのキーワードを無視しますが、`Square`/`Circle` などの実際のクラスは `VMobject.rotate` を経由し、こちらには **`**kwargs` パラメータがない**ため、余分なキーワードを1つ渡すと即座に `TypeError` が発生します。 |

> **戻り値**: `self`。`rotate_about_origin(angle, axis)` は `rotate(angle, axis, about_point=ORIGIN)` と等価で、自身の中心ではなく**シーンの原点**を中心に回転します。

#### サンプル: `rotate` と `Rotate` アニメーションの違い

長方形はまず `animate.rotate` で90°回転し（これは連続的な回転ではなく補間です）、次に指定した点を中心に60°回転し、その後 `Rotate` アニメーションで連続的に180°回転し、最後に `rotate_about_origin` で原点を中心に90°回転します。

```python
from real_time_manim import Scene, Rectangle, \
    GREEN, UP, LEFT, DEGREES, FadeIn, Rotate
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というManimシーンを"win"というRTMウィンドウにバインド
        rect = Rectangle(width=2.4, height=1.0, color=GREEN, fill_opacity=0.5)   # 回転が見やすい長方形
        self.add(rect)   # シーンに追加
        win.play(rect.animate.rotate(90 * DEGREES), run_time=0.6)   # 自身の中心を基準に90°回転（ラジアン = 90*DEGREES）
        win.play(rect.animate.rotate(60 * DEGREES, about_point=LEFT * 2), run_time=0.6)   # 指定した点を中心に回転
        win.play(Rotate(rect, angle=180 * DEGREES), run_time=0.8)   # "animate.rotate"は補間のみ。連続回転にはRotateアニメーションを使用
        win.play(rect.animate.rotate_about_origin(90 * DEGREES), run_time=0.6)   # シーンの原点(0,0,0)を中心に回転
        win.play(Wait(0.4))   # 0.4秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 緑の長方形が4つのステップを経ます。

- `animate.rotate(90°)` は自身の中心を基準に回転します（画面上で見えるのは「フェードアクロス」補間で、中間フレームがつぶれ、モーションを通じた回転ではありません！）。
- `about_point=LEFT * 2` では、左側の点を中心に60°回転し、扇形を描きます。
- `Rotate(rect, angle=180°)` は**アニメーションクラス**で、画面上で半円を連続的に回転します。
- 最後に `rotate_about_origin(90°)` で、フレーム中央の原点を中心に90°公転します。

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-rotate.mp4" controls width="560"></video>

> 注意: `.animate.rotate(...)` は**回転後の状態への補間**のみを行い（点から点への線形遷移で、中間フレームが崩れます）、角度による連続的な回転は行いません。実際の回転には `Rotate` / `Rotating` アニメーションクラスを使用してください。`axis` は3Dパラメータで、2Dで変更しても通常は目に見える効果はありません（例外は `RIGHT` 軸周りの180°回転で、上下のミラーに相当します。`flip` を参照）。

### flip

```python
def flip(axis: Vector3DLike = UP, *, about_point: Point3DLike | None = None,
         about_edge: Vector3DLike | None = None) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `axis` | vector | `UP` | ミラー軸（その軸周りに180°回転）。`UP`（垂直軸）=**左右**ミラー、`RIGHT`（水平軸）=**上下**ミラー — 直感に反します。 |
| `about_point` | point または `None`（キーワード） | `None` | ミラーの基準点。`None` は自身の中心を使用します。 |
| `about_edge` | vector または `None`（キーワード） | `None` | ミラーの基準辺。 |

> **戻り値**: `self`。実装は単に `rotate(PI, axis, ...)` で、`axis` 周りに180°回転します。したがって `axis` は**回転軸**であり、「反転する辺」ではありません。

#### サンプル: `flip` の2つの軸の方向

右が高く左が低い線: `axis=UP` で左高/右低に反転し（左右ミラー）、次に `axis=RIGHT, about_point=RIGHT * 2` で右高/左低に戻ります（右側の基準点を中心とした上下ミラー）。

```python
from real_time_manim import Scene, Line, \
    YELLOW, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class FlipDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というManimシーンを"win"というRTMウィンドウにバインド
        s = Line(LEFT * 2, RIGHT * 2 + UP * 1.2, color=YELLOW)   # 右が高く左が低い線：ミラーが見やすい
        self.add(s)   # シーンに追加
        win.play(s.animate.flip(axis=UP), run_time=0.6)   # 垂直軸周りに180°回転 = 左右ミラー
        win.play(s.animate.flip(axis=RIGHT, about_point=RIGHT * 2), run_time=0.6)   # 水平軸周りに180°回転 = 上下ミラー、基準点は右
        win.play(Wait(0.4))   # 0.4秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 右が高く左が低い黄色の線が「矢印」の役割を果たします。`flip(axis=UP)` は垂直軸周りに180°反転させ、線は左高/右低になります（**左右**が入れ替わる）。次に `flip(axis=RIGHT, about_point=RIGHT * 2)` は右側の基準点で水平軸周りに180°反転させ、線は右高/左低に戻りますが、基準点が右にあるため線全体が右にオフセットされます。この2ステップで「axisは回転軸である」ことが明確になります。

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-flip.mp4" controls width="560"></video>

> 注意: `axis=UP` は**左右**ミラー、`axis=RIGHT` は**上下**ミラーです。「`axis` が指す辺が反転する」と読まないでください。それは回転軸です（垂直軸周りに半回転すると自然に左右が入れ替わります）。テキストに反射（上下反転）を与えるには `flip(axis=RIGHT)` を使用します。

### stretch / stretch_about_point

```python
def stretch(factor: float, dim: int, *, about_point: Point3DLike | None = None,
            about_edge: Vector3DLike | None = None) -> Self
def stretch_about_point(factor: float, dim: int, point: Point3DLike) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `factor` | `float` | — | その方向への伸縮係数（アスペクト比は保持しません）。 |
| `dim` | `int` | — | **のみ** `0`=x, `1`=y, `2`=z。 |
| `about_point` | point または `None`（キーワード） | `None` | 基準点。`None` は自身の中心を使用します。 |
| `about_edge` | vector または `None`（キーワード） | `None` | 基準辺。 |
| `point` | point | — | `stretch_about_point` のみ: 固定されたままの点（位置引数形式）。 |

> **戻り値**: `self`。`stretch_about_point(factor, dim, point)` は `stretch(factor, dim, about_point=point)` の位置引数形式です。これは `stretch_to_fit_width` などのメソッドの基盤です。

#### サンプル: `stretch` による1次元伸縮

紫の正方形は、まず水平方向に2.2倍に伸ばされ、次に原点を基準に垂直方向に半分に押しつぶされ、最後に `stretch_about_point` で左端を固定したまま右に伸ばされます。

```python
from real_time_manim import Scene, Square, \
    PURPLE, UP, DOWN, ORIGIN
from real_time_manim.vulkan_bind import MLWindow, Wait

class StretchDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"というManimシーンを"win"というRTMウィンドウにバインド
        sq = Square(color=PURPLE, side_length=1.4, fill_opacity=0.5)   # 紫の正方形
        self.add(sq)   # シーンに追加
        win.play(sq.animate.stretch(2.2, 0), run_time=0.6)   # 水平方向のみ伸長：dim=0
        win.play(sq.animate.stretch(0.5, 1, about_point=ORIGIN), run_time=0.6)   # dim=1で押しつぶし、原点基準
        win.play(sq.animate.stretch_about_point(1.8, 0, sq.get_left()), run_time=0.6)   # 右に伸長、左端固定
        win.play(Wait(0.4))   # 0.4秒待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 紫の正方形が一度に1つの次元で伸縮されます。`stretch(2.2, 0)` はx方向のみ2.2倍に拡大し（平らなバーになります）、`stretch(0.5, 1, about_point=ORIGIN)` はy方向に半分に押しつぶし、**原点**を基準にします（正方形の下辺が上がってきます）。`stretch_about_point(1.8, 0, sq.get_left())` は左端を固定点として右に伸ばし、正方形の左端をその場に固定します。全体を通して1つの次元だけが動き、もう一方は完全に静止しています。これが `scale` との本質的な違いです。

<video src="../../en_US/02-Mobjects/assets/RTM output/04-Scaling-Rotation-and-Stretching-stretch.mp4" controls width="560"></video>

> 注意: `stretch` は**アスペクト比を保持しません**。`scale` は保持します。「幅が5になる」などの目標サイズ調整には `stretch_to_fit_width` / `scale_to_fit_width` を使用してください（[拡大縮小・回転・伸縮（応用）](04b-Scaling-Rotation-and-Stretching-Advanced.md) を参照）。`dim` は絶対軸（`0`/`1`/`2`）なので、回転したオブジェクトを伸縮してもワールド座標軸に沿って引っ張られ、歪みます。

---

関連: [拡大縮小・回転・伸縮（応用）](04b-Scaling-Rotation-and-Stretching-Advanced.md) · [配置](02-Positioning.md)