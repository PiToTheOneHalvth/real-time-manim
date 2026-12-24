# 基本3Dオブジェクト（1）：面の基底クラスとCube

3Dオブジェクトは `ThreeDScene` に配置し、カメラビューを設定（`set_camera_orientation(phi=..., theta=...)`）してからでないと立体形状が表示されません。

このページでは、3Dベクトル面の基底クラス `ThreeDVMobject` と、3つの一般的なプリミティブ `Cube` / `Prism` / `Dot3D` を扱います。

## ThreeDVMobject

```python
ThreeDVMobject(shade_in_3d: bool = True, **kwargs: Any)
```

`VMobject` の3D版であり、すべての3Dベクトル面の基底クラスです。3Dライティングによるシェーディング（「前面が明るく、側面が暗い」という3Dの見た目）が適用されます。日常的な使用では、直接このクラスを構築することは稀で、サブクラス（`Cube` の面、3D化された `Polygon` など）を使用します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `shade_in_3d` | `bool` | `True` | 3Dライティングシェーディングに参加するかどうか。`False` にすると通常の平面オブジェクトのようにシェーディングされます（6面すべて同じ明るさになり、3Dの見た目が消えます） |
| `**kwargs` | `Any` | — | `VMobject.__init__` に転送されます（`stroke_width`、`fill_color` など） |

> **戻り値**: なし（インスタンスを構築します）。基底クラス自体のサンプル動画はありません。ライティング効果は下の `Cube` のサンプルで直接確認できます（2つの立方体の面が異なる明るさで照らされています）。

## Cube

```python
Cube(side_length: float = 2, fill_opacity: float = 0.75, fill_color: ParsableManimColor = BLUE, stroke_width: float = 0, **kwargs)
```

6つの `Square` 面で構成される立方体（`VGroup` のサブクラス）で、既定では半透明の青で、ストロークはありません。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `side_length` | `float` | `2` | 辺の長さ。**任意の正の数を受け付けます** |
| `fill_opacity` | `float` | `0.75` | 塗りの不透明度（0～1）。低くすると背面の面が透けて見えます |
| `fill_color` | `ParsableManimColor` | `BLUE` | 塗りの色。**任意の色定数または16進数を受け付けます** |
| `stroke_width` | `float` | `0` | 面のストローク幅。**任意の非負の数を受け付けます**。既定ではストロークなし |
| `**kwargs` | `Any` | — | `VGroup`/`Mobject` に転送されます |

#### サンプル: `Cube` のバリエーション

既定の半透明の青い立方体と、太いストロークを持つ小さな不透明の緑の立方体を対比させ、`move_camera` で90度回転させて反対側を見せます。

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CubeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # move_cameraは内部でself.playを呼ぶため、先にウィンドウに結線
        title = Text("01-cube", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定して常に視聴者に向ける
        a = Cube(side_length=2, fill_opacity=0.75, fill_color=BLUE)   # 既定値：辺長2、半透明の青、ストロークなし
        b = Cube(side_length=1.2, fill_color=GREEN, fill_opacity=1.0, stroke_width=6)   # 不透明の緑、太いストローク
        b.next_to(a, RIGHT, buff=1.2)   # 既定の立方体の右に配置
        tag1 = Text("default", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("solid + stroke", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two cubes to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 斜めからの視点に設定
        win.play(Wait(1.5))   # 1.5秒停止して3D効果を見る
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # 90度の周回アニメーションで反対側を見る
        win.play(Wait(1.6))   # 1.6秒停止して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：まずRTMウィンドウを開き、シーンをバインドし、サンプルタイトルを画面に固定します。

次に2つの立方体を配置します。左側は既定値（辺長2、半透明の青、ストロークなし）、右側は調整版（辺長1.2、不透明の緑、ストローク6）で、それぞれに地面ラベルを付けます。

`set_camera_orientation` で1フレームで斜めからの視点に切り替え、1.5秒停止します。その後 `move_camera` で90度の周回アニメーションを行い、回転するにつれて立方体の側面の明るさが変化するのが見えます。これが3Dライティングシェーディングの効果です。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-cube.mp4" controls width="560"></video>

> 注意:
>
> - `move_camera` は内部で `self.play` を呼びます。RTMでは先に `self.play = win.play` と書く必要があります。そうしないとカメラは動きません。
> - `Cube` の既定は `fill_opacity=0.75`（半透明）なので、背面の面がかすかに透けて見えます。不透明にするには `1.0` を渡します。
> - ラベルは通常の3Dテキスト（地面に寝ています）で、視点とともに傾きます。これがまさに3D空間に存在する証拠です。

## Prism

```python
Prism(dimensions: Vector3DLike = [3, 2, 1], **kwargs)
```

`Cube` の一般化で、3つの辺長 `[x, y, z]` に引き伸ばされた直方体です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `dimensions` | `Vector3DLike` | `[3, 2, 1]` | 3つの辺長 `[x, y, z]`。**任意の3つの正の数を受け付けます** |
| `**kwargs` | `Any` | — | `Cube` と同じ（`fill_color`、`fill_opacity`、`stroke_width` など） |

#### サンプル: `Prism` のバリエーション

既定の平らな `[3, 2, 1]` 直方体と、背が高く細い赤の `[1, 1, 3]` プリズムを対比させ、90度周回して3つの辺の比率を示します。

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PrismDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # move_cameraは内部でself.playを呼ぶため、先にウィンドウに結線
        title = Text("01-prism", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        a = Prism(dimensions=[3, 2, 1])   # 既定の辺長 [x, y, z] = [3, 2, 1]
        b = Prism(dimensions=[1, 1, 3], fill_color=RED, fill_opacity=0.6)   # 背が高く細い赤のプリズム
        b.next_to(a, RIGHT, buff=1.2)   # 既定のプリズムの右に配置
        tag1 = Text("[3, 2, 1]", font_size=26, color=GREY_B).next_to(a, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("[1, 1, 3]", font_size=26, color=GREY_B).next_to(b, DOWN, buff=1.0)   #bottom-right label
        self.add(a, b)   #add the two prisms to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # 斜めからの視点に設定
        win.play(Wait(1.5))   # 1.5秒停止して辺長の違いを見る
        self.move_camera(theta=-150 * DEGREES, run_time=2.3)   # 90度の周回アニメーション
        win.play(Wait(1.6))   # 1.6秒停止して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：2つのプリズムを配置します。左側は既定の `[3, 2, 1]`（幅広で平ら）、右側は色を変えた半透明の赤 `[1, 1, 3]`（細くて高い）で、それぞれに辺長を表示する地面ラベルを付けます。斜めからの視点で1.5秒停止した後、90度周回し、側面に達すると `[1, 1, 3]` の「高い柱」が直立しているのがはっきり見えます。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-prism.mp4" controls width="560"></video>

> 注意: `Prism` は `Cube` を3辺に沿って再スケールしたものです。`dimensions` の順序は `[x, y, z]`（zが垂直）なので、入れ替えないでください。`[1, 1, 1]` を渡すと辺長1の `Cube` になります。

## Dot3D

```python
Dot3D(point: Point3D = ORIGIN, radius: float = DEFAULT_DOT_RADIUS, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] | None = (8, 8), **kwargs)
```

`Sphere` の特殊化で、3D空間内の点をマークするために使用される低解像度の小さな球です（2Dの `Dot` の3D版）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `point` | `Point3D` | `ORIGIN` | 球の中心。**`[x, y, z]` または `UR` のような方向ベクトルを受け付けます** |
| `radius` | `float` | `DEFAULT_DOT_RADIUS` (0.08) | 半径。**任意の正の数を受け付けます**。サンプルでは見やすくするために `0.4` / `0.5` を使用しています |
| `color` | `ParsableManimColor` | `WHITE` | 色 |
| `resolution` | `int \| tuple[int,int] \| None` | `(8, 8)` | u/vのサンプル数。大きいほど滑らかで遅くなります。サンプルではファセットの見た目を対比するために `(4, 2)` を使用しています |
| `**kwargs` | `Any` | — | `Sphere` に転送されます |

#### サンプル: `Dot3D` のバリエーション

3つの拡大された球：大きな赤い球は点をマークし、2つの緑の球は非常に低い解像度 `(4, 2)` と既定の `(8, 8)` の滑らかさを比較します。

```python
from real_time_manim import (
    ThreeDScene, Cube, Prism, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, UR, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class Dot3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # move_cameraは内部でself.playを呼ぶため、先にウィンドウに結線
        title = Text("01-dot3d", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        big = Dot3D(2 * UR, radius=0.5, color=RED)   # 3D点をマークする大きな赤い球
        rough = Dot3D(LEFT * 2.5 + DOWN, radius=0.4, color=GREEN, resolution=(4, 2))   # 非常に低い解像度：鋭いファセット
        smooth = Dot3D(RIGHT * 2.5 + DOWN, radius=0.4, color=GREEN)   # 既定の (8, 8)：少し滑らか
        tag1 = Text("res=(4,2)", font_size=26, color=GREY_B).next_to(rough, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("default (8,8)", font_size=26, color=GREY_B).next_to(smooth, DOWN, buff=1.0)   #bottom-right label
        self.add(big, rough, smooth)   #add the three dots to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # 斜めからの視点に設定
        win.play(Wait(1.5))   #hold 2.4s to compare resolutions
        win.play(rough.animate.scale(2.2).shift(UP * 0.35),   #zoom (4,2): the facets show clearly
                 smooth.animate.scale(2.2).shift(UP * 0.35),   #same zoom for (8,8): smooth edges
                 run_time=2.0)
        win.play(Wait(1.6))   #hold 1.6s to finish
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：3つの拡大された球を3D空間に配置します。

- 右上に大きな赤い球（`radius=0.5`）があり、座標で点をマークする方法を示しています。
- 左下に緑の球があり、`resolution=(4, 2)` を使用して面の数が非常に少なく、鋭いファセットを持っています。
- 右下に緑の球があり、既定の `(8, 8)` を使用して明らかに滑らかです。

90度周回すると、低解像度の球の「多角形のエッジ」が高解像度の滑らかな表面と隣り合って見えます。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01-Basic-3D-Objects-dot3d.mp4" controls width="560"></video>

> 注意:
>
> - `Dot3D` の既定の `radius=0.08` は非常に小さいです。クリップでは見えるように0.4～0.5に拡大しています。実際の点をマークするときは、シーンのスケールに合った半径を選んでください。
> - `resolution` が低いほどレンダリング時間が短くなります。マーキング目的ではそのままでも十分です。

---

関連: [基本3Dオブジェクト（2）](01b-基本3Dオブジェクト-2-線分-矢印-回転体.md) · [曲面](02-3D曲面-Surface-Sphere-Torus.md)
