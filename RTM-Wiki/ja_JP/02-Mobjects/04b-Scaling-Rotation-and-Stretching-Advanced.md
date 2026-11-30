# 拡大縮小、回転、伸縮（応用）

目標サイズへの適合と、頂点ごとのカスタム変換 — 「幅 = 7」のような指標で mobject のサイズを決めたり、すべての頂点に独自の写像を適用したりします。以下のすべてのメソッドは `self` を返します。

## パラメータ

### rescale_to_fit

```python
def rescale_to_fit(length: float, dim: int, stretch: bool = False, **kwargs: Any) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `length` | `float` | — | 目標の長さ |
| `dim` | `int` | — | **のみ** `0`=幅、`1`=高さ、`2`=奥行き |
| `stretch` | `bool` | `False` | `False` はその長さに比例して拡大縮小します。 `True` はこの次元のみをその長さに伸縮させます（歪みます） |
| `**kwargs` | `Any` | — | 内部の `scale` / `stretch` に渡されます（例：`about_point=`） |

> **返り値**: self。これは「**1 つの次元の長さ**」のための一般的なエントリポイントです。6 つの `scale_to_fit_*` / `stretch_to_fit_*` メソッドはすべてこれの糖衣構文です。

#### サンプル: `rescale_to_fit` 比例 vs 伸縮

1×1 の正方形は、まず幅を 4 に設定され（`stretch=False`、比例なので高さも 4 になります）、次に高さを 1 に強制されます（`stretch=True`、幅は 4 のまま）。

```python
from real_time_manim import Scene, Square, \
    BLUE
from real_time_manim.vulkan_bind import MLWindow, Wait

class RescaleDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        sq = Square(color=BLUE, side_length=1.0, fill_opacity=0.5)   # 1×1 の正方形
        self.add(sq)   # シーンに追加
        win.play(sq.animate.rescale_to_fit(4.0, 0), run_time=0.6)   # 幅を 4.0 に設定: stretch=False、比例
        print("after proportional: width =", round(sq.width, 2), "height =", round(sq.height, 2))   # 4.0 4.0
        win.play(sq.animate.rescale_to_fit(1.0, 1, stretch=True), run_time=0.6)   # 高さを 1.0 に強制: この次元のみを押しつぶす
        print("after stretch: width =", round(sq.width, 2), "height =", round(sq.height, 2))   # 4.0 1.0
        win.play(Wait(0.4))   # 0.4 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 1×1 の正方形はまず `rescale_to_fit(4.0, 0)` を呼び出します — `dim=0` は目標の幅が 4 であることを意味し、`stretch=False` なので比例して拡大縮小され、正方形は大きな 4×4 の正方形になります（コンソールには `4.0 4.0`）。次に `rescale_to_fit(1.0, 1, stretch=True)` — `dim=1` は高さ 1 を目標とし、`stretch=True` はその次元のみを押しつぶし、平らな 4×1 のバーになります（コンソールには `4.0 1.0`）。

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-rescale.mp4" controls width="560"></video>

> 注意: `stretch=False`（デフォルト）の場合、その次元に沿って比例して拡大縮小され、他の 2 つの次元もそれに従います。 `dim=2`（奥行き）は平面オブジェクトには影響せず、3D でのみ使用されます。「幅を 5 にする」という日常的な用途では、直接 `stretch_to_fit_width(5)` または `scale_to_fit_width(5)` と書く方が便利です — 次のセクションを参照してください。

### scale_to_fit_* / stretch_to_fit_*（6 つあります）

```python
def scale_to_fit_width(width: float, **kwargs: Any) -> Self    # stretch_to_fit_width(width, ...)
def scale_to_fit_height(height: float, ...) -> Self            # stretch_to_fit_height(height, ...)
def scale_to_fit_depth(depth: float, ...) -> Self              # stretch_to_fit_depth(depth, ...)
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `width` / `height` / `depth` | `float` | — | 目標サイズ |
| `**kwargs` | `Any` | — | 渡されます（例：`about_point=`） |

> **返り値**: self。**`scale_*` はアスペクト比を保持します**（`rescale_to_fit(..., stretch=False)` と同等）。一方、**`stretch_*` は歪ませます**（その次元のみを調整し、`stretch=True` と同等）。`*_depth` は 2D オブジェクトにとって安全な何もしない操作です。

#### サンプル: `scale_to_fit` vs `stretch_to_fit`

2 つの 1×1 の長方形: 左側は `scale_to_fit_*` を使用し（比例。2 回目の呼び出しで 1×1 に戻ります）、右側は `stretch_to_fit_*` を使用します（歪み。最終的に 3×1 になります）。

```python
from real_time_manim import Scene, Rectangle, \
    BLUE, RED, UP, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class FitDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        a = Rectangle(width=1.0, height=1.0, color=BLUE, fill_opacity=0.4)   # 左: アスペクト比を保持するペア
        a.shift(LEFT * 4.0 + UP * 1.4)
        b = Rectangle(width=1.0, height=1.0, color=RED, fill_opacity=0.4)   # 右: 歪ませるペア
        b.shift(RIGHT * 4.0 + UP * 1.4)
        self.add(a, b)   # シーンに追加
        win.play(a.animate.scale_to_fit_width(3.0), run_time=0.6)   # 比例: 幅 3 は高さも 3 にします
        a.scale_to_fit_height(1.0)   # 比例: 高さを 1 に設定すると、幅も 1 に戻ります
        print("after scale_to_fit:", round(a.width, 2), round(a.height, 2))   # 1.0 1.0
        win.play(b.animate.stretch_to_fit_width(3.0), run_time=0.6)   # 幅のみを伸ばし、高さは変更されません
        b.stretch_to_fit_height(1.0)   # 高さのみを押しつぶします
        print("after stretch_to_fit:", round(b.width, 2), round(b.height, 2))   # 3.0 1.0
        win.play(Wait(0.4))   # 0.4 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 2 つの 1×1 の長方形が並んで、比較のために同じ 2 つの「サイズ適合」呼び出しを通過します。左側の青い長方形は `scale_to_fit_*` を使用します: 幅を 3 に設定すると、**アスペクト比が保持される**ため 3×3 になり、その後高さを 1 に設定すると全体が 1×1 に縮小されます。右側の赤い長方形は `stretch_to_fit_*` を使用します: 幅を 3 に設定すると幅だけが伸び（平らな 3×1 のバー）、高さを 1 に設定しても既にそうであるため変わりません。コンソールには `1.0 1.0` と `3.0 1.0` が出力されます — 一方は比率を保持し、他方は 1 つの次元を保持します。

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-fit.mp4" controls width="560"></video>

> 注意: 2 つのファミリーの**名前は 1 文字だけ異なり**、タイプミスはオブジェクトを歪ませます: 形状を保つには `scale_to_fit_*` を、1 つの次元を正確に制御するには `stretch_to_fit_*` を使用してください。`*_depth` は 2D オブジェクトにとって安全です（`length_over_dim(2)` は 0 なのでゼロ除算はありません — テスト済みの何もしない操作です）。

### pose_at_angle

```python
def pose_at_angle(**kwargs: Any) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `**kwargs` | `Any` | — | `rotate` に渡されます（例：`about_point=`） |

> **返り値**: self。`rotate(TAU / 14, RIGHT + UP, **kwargs)` と同等です — 360°/14 ≈ 25.7° の回転を対角軸周りに行う、3D オブジェクトの「自然な表示角度」です。

#### サンプル: `pose_at_angle` でポーズを取る

三角形が対角軸周りに 25.7° ポーズを取ります（斜め投影後、そのバウンディングボックスは縮小します）。右側の灰色の三角形は参照としてそのまま残ります。

```python
from real_time_manim import Scene, Triangle, \
    YELLOW, GREY, RIGHT, UP
from real_time_manim.vulkan_bind import MLWindow, Wait

class PoseDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        tri = Triangle(color=YELLOW, fill_opacity=0.4).scale(1.2)   # ポーズを取る三角形
        flat = Triangle(color=GREY, fill_opacity=0.3).shift(RIGHT * 3.2)   # ポーズを取らない参照
        self.add(tri, flat)   # シーンに追加
        print("before pose: width =", round(tri.width, 2))   # ポーズ前の幅
        win.play(tri.animate.pose_at_angle(), run_time=0.7)   # rotate(TAU/14, RIGHT + UP) と同等
        print("after pose: width =", round(tri.width, 2), "height =", round(tri.height, 2))   # 斜め投影後は小さくなります
        win.play(Wait(0.4))   # 0.4 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 黄色の三角形は `pose_at_angle()` を再生します — `RIGHT + UP` 対角軸周りの 25.7° の回転で、オブジェクトを傾け、2D キャンバス上で斜めの押しつぶしとして現れます。コンソールには幅が 2.08 から 1.98 に縮小したと出力されます。右側の灰色の三角形は比較のためにそのまま残り、画面上の 2 つの輪郭の違いはまさにこの角度です。

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-pose.mp4" controls width="560"></video>

> 注意: 名前は少し誤解を招きます — これは「3D 視点の下で良く見える」だけです。2D キャンバス上ではオブジェクトを斜めに押しつぶすだけです。本当の目的は立方体や球などの 3D オブジェクトにデフォルトの角度を与えることです。軸は `RIGHT + UP`（右上の対角線）で、角度は `TAU / 14` に固定されています。角度を変えるには、直接 `rotate` を使用してください。

### apply_function / apply_matrix / apply_complex_function（および 2 つの位置バリアント）

```python
def apply_function(function: MappingFunction, *, about_point: Point3DLike | None = None,
                   about_edge: Vector3DLike | None = None) -> Self
def apply_matrix(matrix: MatrixMN, *, about_point=None, about_edge=None) -> Self
def apply_complex_function(function: Callable[[complex], complex], *,
                           about_point=None, about_edge=None) -> Self
def apply_function_to_position(function: MappingFunction) -> Self
def apply_function_to_submobject_positions(function: MappingFunction) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | callable | — | 点から点への写像 `f(point) -> point`（`apply_matrix` は行列を受け取り、`apply_complex_function` は `(x, y)` を複素数として扱います） |
| `about_point` | 点または `None`（キーワード） | `None` | 変換の基準点。省略した場合、**原点**にデフォルト設定されます。通常の ManimCE 0.21 の `VMobject.apply_function` / `apply_complex_function` は**それを黙って無視します**（上流のバグ）。RTM プロセス内では**尊重されます**（埋め込まれたコピーがそれを転送し、`homotopy.py` のランタイムパッチも加わります — 注を参照）。サンプルはすべて原点を中心に変形するため、パッチされていない CE とフレームごとに比較できます |
| `about_edge` | ベクトルまたは `None`（キーワード） | `None` | 変換の基準となる辺 |

> **返り値**: self。最初の 3 つは**すべての頂点**に作用します（真の変形）。最後の 2 つは**中心**のみを移動します（`apply_function_to_position` は mobject 自身の中心を動かし、`apply_function_to_submobject_positions` は各サブモブジェクトの中心を動かします）。形状は変わりません。

#### サンプル: 5 つの頂点ごと / 位置変換

3 つの円が順番に、頂点ごとのせん断（`apply_function`）、行列せん断（`apply_matrix`）、複素写像（`apply_complex_function`）を示します — **すべて原点を中心に変形**し、その後移動します。下の 2 つのドットは中心のみを動かす 2 つの位置バリアントを示します。

```python
import numpy as np

from real_time_manim import Scene, Circle, Dot, VGroup, \
    BLUE, RED, GREEN, YELLOW, TEAL, UP, DOWN, LEFT, RIGHT
from real_time_manim.vulkan_bind import MLWindow, Wait

class ApplyDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        c1 = Circle(radius=0.8, color=BLUE, fill_opacity=0.4)   # 最初の円: まず原点で変形
        self.add(c1)   # シーンに追加
        win.play(c1.animate.apply_function(
            lambda p: np.array([p[0], p[1] + 0.55 * p[0], p[2]])), run_time=0.6)   # 頂点ごとの写像: y が x とともに増加 = せん断
        win.play(c1.animate.move_to(LEFT * 4.2 + UP * 1.4), run_time=0.4)   # 変形後、左上に移動
        c2 = Circle(radius=0.8, color=RED, fill_opacity=0.4)   # 2 番目の円: まず原点で
        self.add(c2)   # シーンに追加
        win.play(c2.animate.apply_matrix(
            np.array([[1.0, 0.45, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])), run_time=0.6)   # 線形変換: せん断
        win.play(c2.animate.move_to(UP * 1.4), run_time=0.4)   # 変形後、上部中央に移動
        c3 = Circle(radius=0.8, color=GREEN, fill_opacity=0.4)   # 3 番目の円: まず原点で
        self.add(c3)   # シーンに追加
        win.play(c3.animate.apply_complex_function(
            lambda z: np.exp(z) * 0.5), run_time=0.6)   # 複素写像: 円が豆型になります
        win.play(c3.animate.move_to(RIGHT * 4.2 + UP * 1.4), run_time=0.4)   # 変形後、右上に移動
        d1 = Dot(color=YELLOW, radius=0.13).shift(LEFT * 3.0 + DOWN * 1.6)   # 中心のみが動くドット
        self.add(d1)   # シーンに追加
        win.play(d1.animate.apply_function_to_position(lambda p: p + RIGHT * 1.6), run_time=0.5)   # 自身の中心のみを移動
        pair = VGroup(Dot(color=TEAL, radius=0.13), Dot(color=TEAL, radius=0.13))   # 2 つのサブモブジェクト
        pair.arrange(RIGHT, buff=0.4).shift(RIGHT * 1.2 + DOWN * 1.6)
        self.add(pair)   # シーンに追加
        win.play(pair.animate.apply_function_to_submobject_positions(lambda p: p + UP * 0.8), run_time=0.5)   # 各サブモブジェクトの中心を独自の量だけ上にシフト
        win.play(Wait(0.4))   # 0.4 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 3 つの円はすべて**まず原点で変形し、その後移動します** — 青い円の `apply_function` は各点の y をその x だけ上げます（円がせん断に歪みます）、赤い円の `apply_matrix` は 3×3 行列でせん断します（同じ歪みをより数学的に書いたもの）、緑の円の `apply_complex_function` は `(x, y)` を複素数として扱い、写像 `0.5·e^{z}` を適用します（円が豆型になります）。それぞれがその後、単一の `move_to` で左上 / 上部中央 / 右上に配置されます。下の行では、黄色のドットの `apply_function_to_position` は自身の中心のみを平行移動し（ドットには変形する形状がありません）、ティールのペアは `apply_function_to_submobject_positions` を使用して各サブモブジェクトの中心を 0.8 上に動かしながら間隔を維持します。

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-apply.mp4" controls width="560"></video>

> 注意: **通常の ManimCE 0.21 の上流バグ。RTM 側で修正済み**。
>
> `VMobject.apply_function` の実装は `about_point` / `about_edge` を破棄します（内部的に `super.apply_function(function)` を呼び出すだけです）。そのため**通常の CE では**、`Circle` / `Square` / `Text` などのベクトルオブジェクトに対する `apply_function` と `apply_complex_function` は、**`about_point` を渡しても効果がありません** — 常に原点を使用します（テストではオブジェクトが完全に飛ばされます）。`apply_matrix` と `apply_points_function_about_point` は影響を受けず、通常どおり基準点を尊重します。
>
> **RTM プロセス内ではこれは当てはまりません**: 埋め込まれたコピー `real_time_manim/manim/mobject/types/vectorized_mobject.py` は既に基準点を `super` に転送しており、`animations/homotopy.py` の冪等なランタイムパッチは、**外部の manim が先にインポートされた場合**も修正します。そのため RTM では `apply_function(about_point=)` は尊重されます。サンプルでは「**オブジェクトを原点に移動してから変形する**」という回避策を維持しているのは、パッチされていない CE とフレームごとに比較するためだけです。
>
> 2 つの「位置」関数は中心を**即座に**変更します。`.animate` と組み合わせた場合のみ遷移が得られます。形状は変更しません — 形状を変更するには、最初の 3 つを使用してください。

### apply_points_function_about_point

```python
def apply_points_function_about_point(func: MultiMappingFunction,
                                      about_point: Point3DLike | None = None,
                                      about_edge: Vector3DLike | None = None) -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `func` | callable | — | **点配列**を一括処理する関数: `f(points) -> points`。ここで `points` の形状は `(N, 3)` です |
| `about_point` | 点または `None` | `None` | 変換の基準点 |
| `about_edge` | ベクトルまたは `None` | `None` | 変換の基準となる辺 |

> **返り値**: self。内部的には 3 つのステップを踏みます — 「基準点へ平行移動 → `func` を適用 → 平行移動で戻す」 — そして、`scale` / `rotate` / `stretch` などのほぼすべての幾何変換の**共有基盤**です。日常的には `scale` / `rotate` で十分です。点のブロック全体を一度に変更する必要がある場合にのみ直接触れてください。

#### サンプル: 点配列の一括処理

水平線はまず自身の中心を基準に点配列を 1.6 倍し（全体を拡大）、次に全体を 1.4 下に平行移動します。

```python
import numpy as np

from real_time_manim import Scene, Line, \
    BLUE, UP, ORIGIN
from real_time_manim.vulkan_bind import MLWindow, Wait

class PointsFuncDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        ln = Line(LEFT * 1.5, RIGHT * 1.5, color=BLUE)   # 水平線分
        ln.shift(UP * 1.5)
        self.add(ln)   # シーンに追加
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts * 1.6, about_point=ln.get_center()), run_time=0.6)   # 点を一括処理: 中心を基準に 1.6 倍
        win.play(ln.animate.apply_points_function_about_point(
            lambda pts: pts + np.array([0.0, -1.4, 0.0]), about_point=ORIGIN), run_time=0.6)   # 一括平行移動: 全体を下にシフト
        win.play(Wait(0.4))   # 0.4 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 水平線はまず `apply_points_function_about_point(lambda pts: pts * 1.6, about_point=center)` を呼び出します — **点配列全体**（形状 `(N, 3)`）を 1.6 倍します。基準点が線自身の中心なので、効果はその中心を基準にした比例拡大です。2 回目の呼び出しでは `lambda pts: pts + [0, -1.4, 0]` を渡し、点のブロック全体を 1.4 下にシフトします（平行移動は基準点に影響されません）。`func` は配列全体を一度に受け取り、すべての点を一括で計算します — `f(point)` の頂点ごとのループよりも高速です。

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-points_func.mp4" controls width="560"></video>

> 注意: `func` は `(N, 3)` 配列を受け取り、**同じ形状を返す必要があります**。点の数を変更するとレンダリングが乱れます。`apply_function` との違いは「点のブロック全体を一度に」対「頂点ごとのコールバック」です — 前者はオブジェクト全体の拡大縮小/平行移動でよりスムーズで、後者は各点の位置から計算する場合に適しています。「カスタム変換」には、まず既製のメソッド `scale` / `stretch` を優先してください。

### repeat / reverse_points

```python
def repeat(count: int) -> Self
def reverse_points() -> Self
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `count` | `int` | — | 頂点シーケンスを何回繰り返すか（`repeat` のみ） |

> **返り値**: self。`repeat(n)` は頂点シーケンスをそのまま n 回コピーします — **見た目は変わりません**が、点の数が倍になり、一部の遷移アニメーションが滑らかになることがあります。`reverse_points()` はパスの始点と終点を入れ替えます（通常は見た目も変わりませんが、`get_start` / `point_from_proportion` はすべて反転します）。両方ともファミリーツリー全体に作用します。

#### サンプル: `reverse_points` は方向を反転し、`repeat` は点の数を倍にする

開いた円弧: 赤いドットがパスの 25% の位置を示し、`reverse_points()` 後は方向が反転するため円弧の反対側にジャンプします。その後 `repeat(2)` で点の数が 32 から 64 になります。

```python
from real_time_manim import Scene, Arc, Dot, \
    YELLOW, RED, TAU
from real_time_manim.vulkan_bind import MLWindow, Wait

class RepeatRevDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        arc = Arc(radius=1.5, start_angle=0, angle=TAU * 0.7, color=YELLOW)   # 開いた円弧: 始点と終点がはっきり異なる
        mark = Dot(color=RED, radius=0.09).move_to(arc.point_from_proportion(0.25))   # パスの 25% の位置のマーカー
        self.add(arc, mark)   # シーンに追加
        arc.reverse_points()   # パスの方向を反転: 始点と終点が入れ替わる（円弧の見た目は変わらない）
        win.play(mark.animate.move_to(arc.point_from_proportion(0.25)), run_time=0.5)   # 25% の点が方向とともに反対側にジャンプ
        print("points before repeat =", len(arc.points))   # 反転後の点の数
        arc.repeat(2)   # 頂点シーケンスを 2 回繰り返す: 見た目は変わらない
        print("points after repeat =", len(arc.points))   # 倍になる
        win.play(Wait(0.5))   # 0.5 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 252° の黄色い円弧上で、赤いドットは「始点から 25% 進んだ位置」（円弧の右上）を示します。`reverse_points()` はパスの始点と終点を入れ替えます — 円弧の形状はまったく変わりませんが、「25%」は**新しい始点**（以前の終点）から数えられるため、赤いドットは円弧の左下にジャンプします: 方向の変化の視覚的証明です。その後 `repeat(2)` は頂点シーケンスをそのまま再度貼り付け、円弧は同一に見え、コンソールには点の数が 32 から 64 になったと出力されます。

<video src="../../en_US/02-Mobjects/assets/RTM output/04b-Scaling-Rotation-and-Stretching-Advanced-repeat_rev.mp4" controls width="560"></video>

> 注意: `repeat` / `reverse_points` は**点のシーケンス**を変更し、見た目は変えません。そのため画像が変わることを期待しないでください（サンプルでは点の数とドットの位置を出力して検証しています）。反転後、`get_start()` / `get_end()` は入れ替わり、パスの方向に依存する `point_from_proportion` / `proportion_from_point` はすべて新しい方向に沿って計算されます。`repeat` 後は、`point_from_proportion` に渡す割合の意味も変わります（パスが 2 倍になるため）。古い割合をアンカーとして使い続けないようにしてください。

---

関連: [拡大縮小、回転、伸縮](04-Scaling-Rotation-and-Stretching.md) | [測定](03-Measurement.md)