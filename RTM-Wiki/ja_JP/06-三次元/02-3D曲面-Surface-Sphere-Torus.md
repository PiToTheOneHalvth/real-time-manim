# 3D曲面: Surface、Sphere、Torus

`Surface` はパラメトリック曲面の一般的なエントリポイントです。`Sphere` / `Torus`（および [Cone / Cylinder](01b-基本3Dオブジェクト-2-線分-矢印-回転体.md)）はすべてそのサブクラスです。このページのすべての `Surface` サブクラスの色を変更するには、**構築後に `.set_color(...)` を呼び出す**必要があります。コンストラクタの `color=` パラメータは上流で飲み込まれ、効果がありません（各セクションの注意を参照）。

## Surface

```python
Surface(func: Callable[[float, float], np.ndarray], u_range: tuple[float, float] = (0, 1), v_range: tuple[float, float] = (0, 1), resolution: int | Sequence[int] = 32, surface_piece_config: dict = {}, fill_color: ParsableManimColor = BLUE_D, fill_opacity: float = 1.0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = [BLUE_D, BLUE_E], stroke_color: ParsableManimColor = LIGHT_GREY, stroke_width: float = 0.5, should_make_jagged: bool = False, pre_function_handle_to_anchor_scale_factor: float = 0.00001, **kwargs)
```

`func(u, v) -> (x, y, z)` で曲面を定義します。これは `resolution` 個のチェッカーボードセルに分割されます。軸を使用する場合は通常 `lambda u, v: axes.c2p(...)` と記述します。

色付けには一般的に2つのメソッドが使用されます。`set_fill_by_checkerboard(*colors, opacity=None)` は `(u_index + v_index) % n` によって色を循環させ、`set_fill_by_value` は座標値に基づいてグラデーションを適用します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `func` | `Callable[[float,float], np.ndarray]` | required | 3D座標を返すパラメトリック方程式 |
| `u_range` | `tuple[float,float]` | `(0, 1)` | uの区間 |
| `v_range` | `tuple[float,float]` | `(0, 1)` | vの区間 |
| `resolution` | `int \| Sequence[int]` | `32` | intを指定するとuとvの両方を設定します。`(u_res, v_res)`を渡すと個別に設定します。大きく設定することは**非推奨**です。面の数は `u_res × v_res` で増加し、レンダリング時間も同様に増加します。 |
| `surface_piece_config` | `dict` | `{}` | 各面の追加設定 |
| `fill_color` | `ParsableManimColor` | `BLUE_D` | 面の塗り色（`checkerboard_colors` によって上書きされます。これを使用するには、まずチェッカーボードを無効にします） |
| `fill_opacity` | `float` | `1.0` | 不透明度 |
| `checkerboard_colors` | `Iterable[...] \| False` | `[BLUE_D, BLUE_E]` | 交互のチェッカーボード色。チェッカーボードを無効にするには `False` を渡します。 |
| `stroke_color` | `ParsableManimColor` | `LIGHT_GREY` | 各面のストローク色 |
| `stroke_width` | `float` | `0.5` | ストローク幅 |
| `should_make_jagged` | `bool` | `False` | ベジェアンカーを滑らかからポリライン（ギザギザの外観）に切り替えます。 |
| `pre_function_handle_to_anchor_scale_factor` | `float` | `0.00001` | サンプルアンカーのスケール係数（変更しないでください） |
| `**kwargs` | `Any` | — | `VGroup` に転送されます。`color=` はここで飲み込まれます（注意を参照） |

#### サンプル: `Surface` のバリエーション

螺旋ランプのパラメトリック曲面。デフォルトでは青のチェッカーボードです。途中で `set_fill_by_checkerboard` によってその場で緑/黄色の配色に再着色され、その後90°回転します。

```python
import numpy as np
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # move_cameraは内部でself.playを呼び出すため、最初にウィンドウに接続します
        title = Text("02-surface", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        surf = Surface(lambda u, v: [v * np.cos(u), v * np.sin(u), u * 0.5],   # 螺旋ランプのパラメトリック方程式
                       u_range=(0, TAU), v_range=(0.3, 1.8),   # uは1回転し、vは内側/外側の半径に広がる
                       resolution=(16, 8))   # 低解像度：面が読みやすいままレンダリング時間を抑える
        self.add(surf)   # 曲面をシーンに追加
        self.set_camera_orientation(phi=60 * DEGREES, theta=-60 * DEGREES)   # 斜めの視点を設定
        win.play(Wait(1.5))   # デフォルトの青いチェッカーボードを見るために1.5秒待機
        surf.set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)   # メソッド：チェッカーボードをその場で再着色
        win.play(Wait(1.2))   # 新しい色を見るために1.2秒待機
        self.move_camera(theta=-150 * DEGREES, run_time=2.0)   # 90°の回転をアニメーション
        win.play(Wait(1.6))   # 1.6秒待機して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：`lambda u, v` で螺旋ランプを定義します。`u` は方位角を設定して1回転し、高さは `u * 0.5` で上昇します。`v` は内側半径0.3から外側半径1.8までの「スポーク」の長さを設定します。`resolution=(16, 8)` で低解像度のセルに分割されるため、セルがはっきりと読み取れ、レンダリングが高速に保たれます。

デフォルトの青いチェッカーボードを表示するために1.5秒待機し、その後 `set_fill_by_checkerboard([GREEN, YELLOW], opacity=0.85)` でその場で緑/黄色の交互配色に再着色して1.2秒保持し、最後にランプの3D形状を示すために90°回転します。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-surface.mp4" controls width="560"></video>

> 注意:
>
> - `resolution` はレンダリング時間に対する最初の調整ポイントです。面の数 = `u_res × v_res`、各セルは独立したポリゴンです。構造を読み取るには `(16, 8)`（128セル）の例示的な曲面で十分です。デフォルトの `32`（1024セル）は明らかに遅くなります。
> - 再着色に `Surface(..., color=...)` に**依存しないでください**。`Mobject.__init__` が最初に `color=` を適用し、チェッカーボードの面は後で生成されるため、色は上書きされます（上流の動作で、両エンジンで同一）。`set_fill_by_checkerboard(...)` または `.set_fill(...)` で再着色してください。

### set_fill_by_value の引数

座標値（グラデーション）によって曲面を色付けします。サンプルではデモされていません（データ座標に逆変換するために `ThreeDAxes` が必要です。上級者向け）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `axes` | `ThreeDAxes` | required | 点の座標をデータ座標に逆マッピングするために使用されます |
| `colorscale` | `Iterable[color] \| Iterable[(color, pivot value)] \| None` | `None` | 配色。タプル形式ではピボットをカスタマイズできます |
| `axis` | `int` | `2` | どの軸の値で曲面を色付けするか：0=x、1=y、2=z |
| `colors` | (`**kwargs` エイリアス) | - | `colorscale` と同等です。どちらか一方のみを渡すことができます |

## Sphere

```python
Sphere(center: Point3DLike = ORIGIN, radius: float = 1, resolution: int | Sequence[int] | None = None, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, PI), **kwargs)
```

標準的な球体です。`u_range`（方位角）/ `v_range`（極角）を変更して、球冠、半球などを切り取ります。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `center` | `Point3DLike` | `ORIGIN` | 中心 |
| `radius` | `float` | `1` | 半径 |
| `resolution` | `int \| Sequence[int] \| None` | `None` → cairo `(24, 12)` | サンプル解像度。`Surface` と同様に、大きく設定することは**非推奨**です |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | 方位角の範囲 |
| `v_range` | `tuple[float,float]` | `(0, PI)` | 極角の範囲（0 = 北極方向）。`v_range=(0, PI/2)` は上半球を切り取ります |
| `**kwargs` | `Any` | — | `Surface` に転送されます。`color=` は効果がありません。`.set_color(...)` で再着色してください（`Dot3D` は内部的にまさにこれを行います） |

#### サンプル: `Sphere` のバリエーション

完全な球体と、`v_range=(0, PI/2)` で切り取られた上半球（球冠）の比較。90°回転して切り取り境界を示します。

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class SphereDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # move_cameraは内部でself.playを呼び出すため、最初にウィンドウに接続します
        title = Text("02-sphere", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        full = Sphere(radius=1, resolution=(24, 12))   # 完全な球体：uは1回転、vは北極から南極まで
        full.shift(LEFT * 2.5)   # 左側に配置
        half = Sphere(radius=1, resolution=(24, 12), v_range=(0, PI / 2))   # v_rangeが上半球を切り取る
        half.set_color(RED)   # 再着色：Surfaceサブクラスの "color=" パラメータは効果がありません。構築後にset_colorを呼び出します
        half.shift(RIGHT * 2.5)   # 右側に配置
        tag1 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI/2)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two spheres to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 斜めの視点を設定
        win.play(Wait(1.5))   # 球冠の形状を見るために1.5秒待機
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # 90°の回転をアニメーション
        win.play(Wait(1.6))   # 1.6秒待機して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：左側には完全な球体（`v_range` はデフォルトで `(0, PI)`、北極から南極まで1回のスイープ）があります。右側は `v_range` を `(0, PI/2)` に狭めています。極角は赤道までしか到達せず、赤い上半球（球冠）が生成され、開いた底面から内部がかすかに見えます。90°回転すると、切り取り境界（赤道の円）がはっきりと見えます。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-sphere.mp4" controls width="560"></video>

> 注意: `v_range` の0は**北極**方向です。`(0, PI/2)` は上半球、`(PI/2, PI)` は下半球です。`Sphere(..., color=RED)` は効果がありません（`color=` は上流で飲み込まれ、両エンジンで同一）。構築後に `.set_color(RED)` を呼び出してください。これが `Dot3D` が内部的に行っていることです。

## Torus

```python
Torus(major_radius: float = 3, minor_radius: float = 1, u_range: tuple[float, float] = (0, TAU), v_range: tuple[float, float] = (0, TAU), resolution: int | tuple[int, int] | None = None, **kwargs)
```

救命浮輪のような形状のリング/トーラスです。`major_radius` はリングの半径、`minor_radius` はチューブの半径です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `major_radius` | `float` | `3` | 主半径（リングの半径） |
| `minor_radius` | `float` | `1` | 副半径（チューブの半径） |
| `u_range` | `tuple[float,float]` | `(0, TAU)` | リング周りの角度範囲（セグメントを切り取って「曲がったチューブ」を得る） |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | チューブ周りの角度範囲（半分に切ってハーフチューブを得る） |
| `resolution` | `int \| tuple[int,int] \| None` | `None` → cairo `(24, 24)` | サンプル解像度。`Surface` と同様に、大きく設定することは**非推奨**です |
| `**kwargs` | `Any` | — | `Surface` に転送されます。`color=` は効果がありません。`.set_color(...)` で再着色してください |

#### サンプル: `Torus` のバリエーション

完全なリングと、`v_range=(0, PI)` で切り取られたハーフチューブ（チューブ断面で半分にスライス）の比較。90°回転して断面を示します。

```python
from real_time_manim import (
    ThreeDScene, Surface, Sphere, Torus, Text,
    GREEN, GREY_B, RED, YELLOW, PI, TAU,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class TorusDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # move_cameraは内部でself.playを呼び出すため、最初にウィンドウに接続します
        title = Text("02-torus", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        full = Torus(major_radius=1.6, minor_radius=0.5)   # デフォルトの完全リング：リング半径1.6、チューブ半径0.5
        full.shift(LEFT * 2.5)   # 左側に配置
        half = Torus(major_radius=1.6, minor_radius=0.5, v_range=(0, PI))   # v_rangeがチューブの半分を切り取る
        half.set_color(GREEN)   # 再着色：Surfaceサブクラスの "color=" パラメータは効果がありません。構築後にset_colorを呼び出します
        half.shift(RIGHT * 2.5)   # 右側に配置
        tag1 = Text("full ring", font_size=24, color=GREY_B).next_to(full, DOWN, buff=1.0)   #bottom-left label
        tag2 = Text("v_range=(0,PI)", font_size=24, color=GREY_B).next_to(half, DOWN, buff=1.0)   #bottom-right label
        self.add(full, half)   #add the two tori to the scene
        self.add_fixed_in_frame_mobjects(tag1, tag2)   #pin labels to the screen: no tilt, never hidden by solids
        tag1.move_to([-4.0, -2.9, 0])   #bottom-left
        tag2.move_to([4.0, -2.9, 0])   #bottom-right
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES)   # 斜めの視点を設定
        win.play(Wait(1.5))   # ハーフチューブの断面を見るために1.5秒待機
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # 90°の回転をアニメーション
        win.play(Wait(1.6))   # 1.6秒待機して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：左側には縮小された完全なトーラス（リング半径1.6、チューブ半径0.5）があります。右側は `v_range=(0, PI)` を使用してチューブ周りの角度を半分にし、緑のチューブを縦断面に沿って開き、チューブ壁の断面が見えるようにしています。90°横に回転すると、2つの形状の違いが明らかになります。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/02-Surfaces-torus.mp4" controls width="560"></video>

> 注意:
>
> - `Torus` では、`u` はリングの周りを、`v` はチューブの周りを走ります。`u_range` を切り取ると「曲がったチューブのセグメント」になり、`v_range` を切り取ると「開いたチューブ」になります。入れ替えないでください。
> - デフォルトの `major_radius=3` はフレームよりも広いので、実際に使用するときはシーンに合わせて縮小してください。
> - 再着色は `Sphere` と同じです。`.set_color(...)` のみが機能します。

## 深度メッシュ: `MeshBatch`（上級）

`Surface` の面はデフォルトでペインター順に描画されます。その順序では、曲面が自身と交差する場合や、リムが面を通過する場合を解決できません。`MeshBatch` は代わりにGPU深度バッファを通じてクワッドを送信します。

```python
import numpy as np

from real_time_manim import DEGREES, MeshBatch, ThreeDScene
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeshDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを開く
        win.scene = self
        self.set_camera_orientation(phi=58 * DEGREES, theta=0)

        quads = np.array([
            [[-1.5, -1.5, -0.6], [1.5, -1.5, -0.6],
             [1.5, 1.5, -0.6], [-1.5, 1.5, -0.6]],
            [[-0.8, -0.8, 0.6], [0.8, -0.8, 0.6],
             [0.8, 0.8, 0.6], [-0.8, 0.8, 0.6]],
        ], dtype=float)                              # (Q, 4, 3)、ワールド座標
        colors = np.array([
            [[0.2, 0.4, 1.0, 1.0]] * 4,
            [[1.0, 0.5, 0.1, 1.0]] * 4,
        ], dtype=np.float32)                         # (Q, 4, 4)、RGBA

        mesh = MeshBatch()
        mesh.append(quads, colors)
        win.set_mesh(mesh)                           # 毎フレーム送信される
        win.play(Wait(0.8))
        win.close()
```

オレンジのクワッドは `z = 0.6` に、青いクワッドは `z = -0.6` にあります。深度テストにより、オレンジが青を遮蔽します。これを `Surface` と共に使用するには、各面の4つの角を `quads` に入れます。

### `MeshBatch`

| メンバー | 意味 |
| --- | --- |
| `MeshBatch()` | 空のバッチ |
| `append(quads, colors)` | クワッドを追加します。selfを返します |
| `quads` | `(Q, 4, 3)` float、ワールド座標の4つの角 |
| `colors` | `(Q, 4, 4)` float、各角のRGBA（0–1） |
| `build_vertices(viewport, width, height)` | 毎フレームウィンドウによって呼び出されます。NDC + 深度に投影します（手動で呼び出すことはまれです） |

手動でクワッドを書く代わりに、平面の `Surface` をベイクします。

```python
from real_time_manim import MeshBatch

surf = Surface(...)
surf.set_shade_in_3d(False)          # メッシュはフラットな色を保持します
surf.set_stroke(width=0)             # メッシュは面にストロークを描きません
mesh = MeshBatch.from_surface(surf)
win.set_mesh(mesh)
```

| メンバー | 意味 |
| --- | --- |
| `MeshBatch.from_surface(surface)` | すべての面を1つのインデックス付きバッチにベイクします。新しい `MeshBatch` を返します |
| `append_indexed(vertices, quads, colors=None)` | 一意の `(N, 3)` 頂点 + `(Q, 4)` インデックス。共有コーナーは1回だけ投影されます |
| `mark_geometry_dirty()` | プライベートな頂点配列を編集した後、キャッシュされた投影を破棄します |
| `len(mesh)` / `mesh.quad_count` | クワッドの数 |

`from_surface` は、フラットな塗りと3〜4つの角を持つ不透明な面を受け入れます。シェーディングされた面（`shade_in_3d=True`）、半透明の塗り、または可視のストロークは、問題のある面のインデックスとともに `ValueError` を発生させます。意図的にストロークを破棄するには `ignore_strokes=True` を渡します（警告が1回）。ベイクはスナップショットです。後で `Surface` が変換されたり色が変更されたりしても追従しません。再構築するか、配列を編集して `mark_geometry_dirty()` を呼び出してください。

メッシュはその曲面のペインターを置き換えるため、`self.add(surf)` も行わないでください。ジオメトリを移動またはアニメーションするには、以下の `MeshMobject` を使用します。これはシーンモブジェクトなので、`shift`/`rotate`/`.animate` がメッシュを編集します。デフォルトのシェーディングされた `Surface` は `MeshMobject.from_surface(surf, shade=True)` を使用します。

### メッシュのアニメーション: `MeshMobject`

`MeshBatch` はスナップショットです。ベイクされた `Surface` に対する `shift`/`rotate`/`scale` はメッシュには届きません。`MeshMobject` はメッシュをモブジェクトとしてシーンに配置するため、通常のmanim変換（および `.animate`）がメッシュを編集し、ウィンドウが毎フレーム送信します。

```python
from real_time_manim import MeshMobject

surf.set_shade_in_3d(False)
surf.set_stroke(width=0)
mesh = MeshMobject.from_surface(surf)
self.add(mesh)                       # win.set_meshは不要
self.play(mesh.animate.shift(RIGHT * 2))
```

| メンバー | 意味 |
| --- | --- |
| `MeshMobject.from_surface(surface)` | 平面の `Surface` をシーンモブジェクトにベイクします |
| `MeshMobject.from_surface(surface, shade=True)` | `shade_in_3d` の面照明もベイクします |
| `MeshMobject.from_surface(surface, lit=True)` | 基本色を保持し、`win.set_mesh_light` 用の法線を運びます |
| `MeshMobject(vertices, quads, colors=None)` | 明示的な一意の頂点 + `(Q, 4)` インデックス + 各角のRGBA |
| `mesh.quad_count` | クワッドの数 |
| `mesh.to_mesh_batch()` | 変換後に更新されるフレームの `MeshBatch` |

- `MeshMobject` をシーンに追加します。ベイクされた `Surface` も追加しないでください。
- シーン内のすべての `MeshMobject`（`Group` 内にネストされたものも含む）と明示的な `win.set_mesh(...)` バッチは、フレームの単一のネイティブメッシュに統合されます。統合された合計は依然として `MeshBatch.MAX_QUADS` によって制限されます。
- メッシュはペインタープリミティブの前に記録されるため、2Dオーバーレイは上に残ります。他の3Dモブジェクトは深度に関係なくメッシュの後に描画されます（Limitsを参照）。
- 2つの `MeshMobject` 間の `Transform` が各コーナーの色を変更する場合、それらはグラデーションで遷移します。ジオメトリのみの変換は投影キャッシュを保持します。
- `shade=True` はデフォルトの `shade_in_3d=True` 面を受け入れ、manimの2段階の面照明をベイクします：ワールドライトは3Dカメラを持つ最初のフレームで読み取られ、2つのシェーディングストップがクワッドの4つの角に分散され、グリッドはペインターの面ごとのグラデーションのようにそれらを補間します。そのフレームの前に適用された変換（`shift`/`rotate`/`scale`）は含まれます。シェーディングの接線は現在の角から再構築されるため、変換された曲面をベイクした場合と一致します。照明はメッシュ頂点またはワールドライトが変更されたときに更新されるため、後続の変換やライトの移動にも追従します。色のみの変換は補間された色を保持し、カメラの移動だけでは再シェーディングされません（シェーディングはカメラに依存しません）。3Dカメラがない場合、面はフラットな塗り色を保持します。

ウィンドウに取り付けます。

| メソッド | 意味 |
| --- | --- |
| `win.set_mesh(mesh)` | このフレームのメッシュ（`MeshBatch`、`MeshGroup`、またはバッチのリスト）を送信します。`None` は `clear_mesh()` と同じです |
| `win.clear_mesh()` | メッシュを切り離し、ペインターに戻ります |
| `MeshGroup(*batches)` | リスト順に1つのメッシュとして描画される複数のバッチ |

`MeshGroup` を使用すると、独立したパーツがお互いの配列に追加することなく、それぞれのジオメトリを所有できます。

```python
terrain, markers = MeshBatch(), MeshBatch()
win.set_mesh(MeshGroup(terrain, markers))       # または win.set_mesh([terrain, markers])
```

リストの順序は描画順序であり、半透明のクワッドでは重要です。不透明なクワッドは深度バッファによってピクセルごとに解決されます。

### ライティングされたメッシュ（`lit=True`）

上記の `shade=True` パスは、CPU上でmanimの照明を頂点色にベイクします。ネイティブパスは基本色を保持し、面法線をGPUに送信するため、マテリアルはカメラに追従するハイライトを追加できます。

```python
mesh = MeshBatch.from_surface(surf, lit=True)
win.set_mesh(mesh)
win.set_mesh_light(ambient=0.30, diffuse=0.80, specular=0.25, shininess=24)
```

| 引数 | 既定値 | 意味 |
| --- | --- | --- |
| `direction` | `None` | カメラ空間でのライトへの方向。`None` はカメラの `light_source` に追従します |
| `ambient` | 0.35 | 全方向のフラットなライト |
| `diffuse` | 0.75 | ランバート項 |
| `specular` | 0.0 | Blinn-Phongハイライト |
| `shininess` | 32 | ハイライト指数 |

手動で構築されたジオメトリの場合、`MeshBatch(lit=True)` は各クワッドに1つのフラット法線を計算します。`append(quads, colors, normals=...)` と `append_indexed(vertices, quads, colors, normals=...)` は明示的な法線を受け取ります（滑らかなシェーディングの場合は各一意頂点ごとに `(N, 3)`、フラットな面の場合は各コーナーごとに `(Q, 4, 3)`）。法線はワールド空間にあり、送信時にカメラ空間に回転されます。シェーダーは視聴者に向かって法線を反転させるため、開いた両面の曲面は両側がライティングされます。`ambient=1, diffuse=0, specular=0` は非ライティングパスとピクセル単位で同一です。`shade=True` と `lit=True` を1つのメッシュで組み合わせることはできません。

### メッシュに対する深度

メッシュは深度バッファに書き込みます。ペインタープリミティブ（ベクター、テキスト、画像）は、**深度を書き込むことなく**それに対して深度テストを行います。デフォルトでは、テキストと2Dオーバーレイは以前と同様に前面に留まります。3Dベクターまたは画像は、マークした場合に参加します。

```python
label.set_shade_in_3d(True)     # または label.shade_in_3d = True
img.set_shade_in_3d(True)
```

そのペイント単位の深度（manimが3Dコンテンツをソートするために使用するカメラ空間キーと同じ）は、メッシュの `[0, 1]` 範囲にマッピングされるため、メッシュの背後にある部分は隠され、シルエットの外側の部分は引き続き描画されます。フラグのないユニットは深度0にマッピングされ、前面に留まります。

### 制限事項

- クワッドのみ。三角形は自分で分割するか、`MeshBatch.from_surface` / `MeshMobject.from_surface` / 自動の `Surface` パスを使用してください。
- フレームごと：`MAX_MESH_VERTS = 524288` 頂点 — インデックス付き送信パス（`MeshBatch.MAX_QUADS`）で最大131072クワッド。それを超えて追加すると、ネイティブメッシュをクリッピングする代わりに `ValueError` が発生します。直接拡張された配列のみが切り捨てられ、1回の `RuntimeWarning` が発生します。
- `AddMeshIndexed` のない古いネイティブビルドでは、拡張された6頂点フォールバックが使用されます：87381クワッド。
- 複数のバッチがその単一のフレーム予算を共有します。`MeshGroup` は所有権と順序を変更しますが、容量は変更しません。
- `append` は追加します。`win.set_mesh` は毎フレーム現在のバッチを送信し、呼び出しをスタックしません。
- メッシュが最初に描画され、2Dはその後に描画されるため、テキスト、数式、画像は常に上にあります。`MeshMobject` はそれ自体では何も描画しません。ペインターはそれをスキップし、ウィンドウがそのバッチを提供します。
- 重なり合う半透明のクワッドは近似のままです。ピクセルごとのソートはありません。
- インデックス付きバッチは各一意の頂点を1回投影し、その後ネイティブパスのためにクワッドごとに4つの角の頂点（6つのインデックス）を集めます。投影とインデックスバッファは、ビューまたはジオメトリが変更されるまで再利用されます（18kクワッド：再構築に約4.5ms、キャッシュで約0.04ms）。`append` バッチは依然として毎フレーム再投影されます。`AddMeshIndexed` のないネイティブビルドでは、代わりに拡張された6頂点フォールバックが使用されます。
- ペインターに留まる数千の面を持つ `Surface` は、`MeshBatch.from_surface` を指す1回の `RuntimeWarning` を発します（`RTM_AUTO_DEPTH=1` は自動の代替手段です）。

### 自動深度（実験的）

RTM 2.0.3以降、適格な `Surface` は手動で `MeshBatch` を書くことなく深度バッファを使用できます。

```bash
export RTM_AUTO_DEPTH=1
```

```powershell
$env:RTM_AUTO_DEPTH = "1"
```

適格条件：3Dカメラ、トップレベルの `Surface`、不透明な面、`shade_in_3d=False`、ストローク色が塗りと同じ、フレーム内に他のライティングされた3Dジオメトリがないこと。

これは遮蔽を修正しますが、面ごとの `set_fill` / `set_stroke` のPythonコストを削除しません。多くの面がある場合は、1回の配列書き込みで色を更新するか、`MeshBatch` を使用してください。

---

関連: [基本3Dオブジェクト（1）：面の基底クラスとCube](01-基本3Dオブジェクト-1-面の基底クラスとCube.md) · [多面体: Polyhedron ファミリーと凸包](03-多面体-Polyhedron-ファミリーと凸包.md)
