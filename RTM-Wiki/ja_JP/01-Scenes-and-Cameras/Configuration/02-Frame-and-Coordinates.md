# フレームと座標

画像の**論理座標系**: デフォルトでは高さ 8.0、幅 14.222... (= 8×16/9) で、原点が中心です。`to_edge(UP)` や `[7.11, 0, 0]` のような座標はすべてこのボックス内で計算されます。

この一群のキーは RTM における**レイアウト基準値**として機能します。読み取りは問題ありません (レイアウト関数は通常どおり動作し、2 つのエンジンの画像は一致します)。しかし**書き込みは制御されません**。RTM の描画は ManimCE と同じである保証がありません (以前の「曲線が直線と一緒にスケールしない」バグは 2026-10-16 に修正されましたが、2 つのエンジンはまだ異なるタイミングでこれらを読み取ります。以下のサンプルを参照してください)。

カメラを動かしたい場合は、`MovingCameraScene` の `self.camera.frame` を使用してください ([特別なシーン / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md) を参照)。

## 引数

### `frame_width` / `frame_height` / `frame_x_radius` / `frame_y_radius` (論理フレームサイズ)

```python
config.frame_width: float = 14.222222   # 論理ピクチャ幅; frame_x_radius はその半分
config.frame_height: float = 8.0        # 論理ピクチャ高さ; frame_y_radius はその半分
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | 論理ピクチャ高さ (manim 単位)。読み取り可: `to_edge` / `next_to` のマージンはこれから計算されます。**書き込み非推奨**: CE はカメラ構築時に読み取り、RTM は描画変換時にのみ読み取るため、2 つのエンジンの画像が一致する保証はありません (下のサンプル参照。曲線/直線のスケールが不整合だったバグは 2026-10-16 に修正) |
| `frame_width` | `float` | `14.222...` (= 8×16/9) | 論理ピクチャ幅。読み取り可; **書き込み非推奨**、上記と同じ |
| `frame_y_radius` | `float` | `4.0` | `frame_height/2`。書き込むと `frame_height` も変わります。上記と同じ落とし穴 |
| `frame_x_radius` | `float` | `7.111...` | `frame_width/2`。書き込むと `frame_width` も変わります。上記と同じ落とし穴 |

#### サンプル: デフォルトフレーム

画像の四隅に赤い点を置き、中央に正方形と円を置きます。赤い点はフレームの四隅にぴったり接し、正方形は正方形、円は円形です。可視領域は 14.222×8.0 の 16:9 ボックスで、座標変換は均一で歪みがありません。

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameLayoutDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        edge_x = 14.222222 / 2   # 画像の右端の x: = "frame_width" / 2 = "frame_x_radius"
        edge_y = 8.0 / 2   # 画像の上端の y: = "frame_height" / 2 = "frame_y_radius"
        label = Text("frame_width=14.222  frame_height=8.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # フレームサイズを画面にラベル表示
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (edge_x - 0.25), sy * (edge_y - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # 各隅に赤い点: フレームの四隅
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # 正方形: フレームが歪んでいない証拠
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # 円: 同上
        self.add(label)   # ラベルをシーンに追加
        win.play(FadeIn(corners), run_time=0.6)   # 四隅の赤い点をフェードイン
        win.play(Create(sq), Create(circ), run_time=0.8)   # 正方形と円を描画
        win.play(Wait(0.5))   # 0.5 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず `frame_width/2 ≈ 7.111` と `frame_height/2 = 4.0` から可視領域の四隅を計算し、それぞれに赤い点を配置します。その後、中央に正方形と円を描画します。

フレームのアスペクト比が間違っていれば、円は楕円に、正方形は長方形に伸びます。ビデオでは両方とも標準的な形状で、赤い点は四隅にぴったり位置し、可視領域が 14.222×8.0 の 16:9 ボックスであることを示しています。上部のテキストは現在のフレームサイズを表示します。

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_layout.mp4" controls width="560"></video>

> 注意: `edge_x = 14.222222 / 2` のようにコードに直接書く定数が最も堅牢です (manim の `config` デフォルトと一致)。`config.frame_x_radius` を直接読み取ることもでき、デフォルトでは同じ結果になります。
>
> 赤い点は 0.25 内側に引かれているため、画面外に出ずに境界を明らかにします。近すぎると画面端が点の半分を切り取ります。

#### サンプル: フレームの書き換え (2 つのエンジンの動作が異なる)

同じコードが `__init__` で `config.frame_x_radius` / `frame_y_radius` を半分にし (フレーム 7.11×4.0)、同じオブジェクトを配置します。

- **ManimCE では視野が実際に半分になります** (カメラは構築時に config を読み取り、画像は画面全体に拡大されます)。
- **RTM では直線と曲線が同じ倍率でスケールします** (曲線変換バグは 2026-10-16 に修正。RTM は描画変換時に同じ `config` キーを読み取ります)。

両者は結果的に一致します。このサンプルビデオは 2026-10-17 に再レンダリングされました (`mean|diff|` 0.417、`frames>4.0: 0`)。

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameOverrideDemo(Scene):
    def __init__(self, **kwargs):
        self._saved = (config.frame_x_radius, config.frame_y_radius)   # まずデフォルトの 2 つの半径を記憶
        config.frame_x_radius = 3.555   # "frame_x_radius" を書き換え: 画像の幅が 7.11 になる
        config.frame_y_radius = 2.0     # "frame_y_radius" を書き換え: 画像の高さが 4.0 になる
        super().__init__(**kwargs)   # ここでカメラが構築され、CE は変更されたフレームを読み取る

    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        label = Text("frame_x_radius=3.555  frame_y_radius=2.0", font_size=34,
                     color=WHITE).to_edge(UP, buff=0.3)   # 書き換えた半径を画面にラベル表示
        corners = VGroup(*[
            Dot(color=RED, radius=0.1).move_to([sx * (3.555 - 0.25), sy * (2.0 - 0.25), 0])
            for sx in (-1, 1) for sy in (-1, 1)])   # 書き換えたフレームに合わせて配置した四隅の赤い点
        sq = Square(side_length=1.6, color=YELLOW).set_stroke(width=4).shift(LEFT * 1.2)   # 正方形: 前のサンプルと同じ
        circ = Circle(radius=0.8, color=GREEN).shift(RIGHT * 1.2)   # 円: 前のサンプルと同じ
        self.add(label)   # ラベルをシーンに追加
        win.play(FadeIn(corners), run_time=0.6)   # 四隅の赤い点をフェードイン
        win.play(Create(sq), Create(circ), run_time=0.8)   # 正方形と円を描画
        win.play(Wait(0.5))   # 0.5 秒待機
        win.close()   # RTM ウィンドウを閉じる
        config.frame_x_radius, config.frame_y_radius = self._saved   # 後のサンプルに影響しないようデフォルトを復元
```

このコードの動作: 前のサンプルとまったく同じオブジェクトを配置しますが、最初に `__init__` で 2 つのフレーム半径を 3.555 / 2.0 に変更し (つまりフレーム 7.11×4.0)、シーンを構築してから最後に復元します。

変更はすべて描画にあります。ManimCE は新しいフレームを読み取り、視野が半分になり、同じオブジェクトが画面全体に広がります。RTM は描画変換時に同じ `config.frame_height` を読み取り、直線と曲線が同じ倍率でスケールし、最終画像は ManimCE と一致します (曲線/直線の変換不整合は 2026-10-16 に修正、クリップは 2026-10-17 に再レンダリング)。

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-frame_override.mp4" controls width="560"></video>

> 注意:
>
> - **`config` のフレームキーを変更してフレームを調整しないでください**。CE と RTM はそれぞれ独自の理解を持っており (CE はカメラ構築時に読み取り、RTM は描画変換時に読み取る)、画像が一致する保証はありません。
> - 目的の視野を得るには、`MovingCameraScene` の `self.camera.frame.animate.set(width=...)` を使用してください ([特別なシーン / 01-MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md))。その経路は両エンジンで一貫しています。
> - `config` はグローバルです。サンプルの後に必ず復元してください。そうしないと、以降のすべてのシーンのレイアウトも縮小されます。

### `top` / `bottom` / `left_side` / `right_side` (辺の中点)、`aspect_ratio` / `frame_size` (読み取り専用)

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `top` / `bottom` | `Vector3D` | `[0, ±4, 0]` | 読み取り専用: 上/下辺の中点の座標。ラベルを配置するときは単に `move_to(config.top)` |
| `left_side` / `right_side` | `Vector3D` | `[±7.111..., 0, 0]` | 読み取り専用: 左/右辺の中点の座標。上記と同じ |
| `aspect_ratio` | `float` | `1.777...` | 読み取り専用: ピクセルアスペクト比 = 16/9。書き込み不可: RTM の出力は 1920×1080 に固定されており、フレームは常に 16:9 |
| `frame_size` | `tuple[int, int]` | `(1920, 1080)` | 読み取り専用: `(ピクセル幅, ピクセル高さ)`。上記と同じ |

#### サンプル: 辺の中点

`top` / `bottom` / `left_side` / `right_side` の位置に 4 つの赤い点を配置し、それらの名前でラベル付けします。白いカーソルがそれらを一周します。これら 4 つの座標はレイアウトを行う際に最も便利なアンカーです。

```python
from real_time_manim import (
    config,
    Scene, Square, Circle, Dot, Text, VGroup,
    WHITE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        edge_x = 14.222222 / 2   # 画像の右端の x: "right_side" の x 座標
        edge_y = 8.0 / 2   # 画像の上端の y: "top" の y 座標
        pts = VGroup(
            Dot(color=RED, radius=0.12).move_to([0, edge_y - 0.3, 0]),   # top: 上辺の中点
            Dot(color=RED, radius=0.12).move_to([edge_x - 0.3, 0, 0]),   # right_side: 右辺の中点
            Dot(color=RED, radius=0.12).move_to([0, -edge_y + 0.3, 0]),   # bottom: 下辺の中点
            Dot(color=RED, radius=0.12).move_to([-edge_x + 0.3, 0, 0]),   # left_side: 左辺の中点
        )
        names = VGroup(
            Text("top", font_size=28, color=YELLOW).next_to(pts[0], DOWN, buff=0.15),
            Text("right_side", font_size=28, color=YELLOW).next_to(pts[1], LEFT, buff=0.25),
            Text("bottom", font_size=28, color=YELLOW).next_to(pts[2], UP, buff=0.15),
            Text("left_side", font_size=28, color=YELLOW).next_to(pts[3], RIGHT, buff=0.25),
        )
        walker = Dot(color=WHITE, radius=0.18).move_to(pts[3])   # カーソル: "left_side" から開始
        self.add(pts, names, walker)   # 4 つの辺の点、4 つの名前行、カーソルをシーンに追加
        win.play(FadeIn(pts), FadeIn(names), run_time=0.6)   # 4 つの辺の点と名前をフェードイン
        win.play(walker.animate.move_to(pts[0]), run_time=0.5)   # カーソルが "top" へ移動
        win.play(walker.animate.move_to(pts[1]), run_time=0.5)   # カーソルが "right_side" へ移動
        win.play(walker.animate.move_to(pts[2]), run_time=0.5)   # カーソルが "bottom" へ移動
        win.play(Wait(0.5))   # 0.5 秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 4 つの赤い点をそれぞれ上、右、下、左の辺の中点に配置し (座標は `±frame_x_radius`、`±frame_y_radius`)、その隣に名前をラベル付けします。その後、白いカーソルが `left_side` から始まり、`top`、`right_side`、`bottom` の順に移動します。

ビデオでは、これら 4 つのアンカーが画像の 4 辺の正確な中心に接しているのがはっきり見えます。レイアウトを書くときは、辺にぴったり付けるためにこれらを使うか、単に `move_to(config.top)` を使います。

<video src="../../../en_US/01-Scenes-and-Cameras/Configuration/assets/RTM output/02-Frame-and-Coordinates-edge_points.mp4" controls width="560"></video>

> 注意:
>
> - `top` / `bottom` / `left_side` / `right_side` は計算された読み取り専用プロパティです。代入しないでください。何かを辺に配置するには、`move_to(config.top)` または `to_edge(UP, buff=...)` のどちらでも機能します。
> - `aspect_ratio` / `frame_size` も同様に読み取り専用です。「フレームの変更」はできません。RTM のピクセル出力は常に 1920×1080 です (強制補正のデモは [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md) の `MLWindow` サンプルを参照)。

3 つのサンプルのうち、`frame_layout` と `edge_points` はピクセル単位で完全に同一です (114 フレーム / 1.90 秒、156 フレーム / 2.60 秒)。`frame_override` は同じフレーム数 (114 フレーム) で、両者は最終的に一致します (曲線/直線の変換不整合バグは 2026-10-16 に修正、クリップは 2026-10-17 に再レンダリング)。比較については `../../../en_US/01-Scenes-and-Cameras/Configuration/assets/README.md` を参照してください。

---

関連: [01-Quality-and-Output](01-Quality-and-Output.md) | [03-Paths-and-Windows](03-Paths-and-Windows.md) | [05-RTM-Record-and-Window-Options](05-RTM-Record-and-Window-Options.md)