# 多面体: Polyhedron ファミリーと凸包

すべての多面体は `Polyhedron`(`VGroup`) を継承しています。内部的には、`.faces` が面の多角形であり、さらに頂点が `Dot3D` である `.graph` を持ちます。この2つは updater によって結び付けられており、`polyhedron.graph[v]` をドラッグすると、立体全体がそれに合わせて変形します。

このページでは、カスタム多面体 `Polyhedron`、4つのプラトン立体 `Tetrahedron` / `Octahedron` / `Icosahedron` / `Dodecahedron`、および自動凸包 `ConvexHull3D` について説明します。

## Polyhedron

```python
Polyhedron(vertex_coords: Point3DLike_Array, faces_list: list[list[int]], faces_config: dict[str, str | int | float | bool] = {}, graph_config: dict[str, Any] = {})
```

頂点座標テーブル+面インデックステーブル(OFFファイルの考え方)によって定義される凸多面体です。各面の頂点は、リストの順序で最初から最後まで自動的に閉じられます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vertex_coords` | `Point3DLike_Array` | required | 頂点座標のリスト。インデックスが頂点番号になります |
| `faces_list` | `list[list[int]]` | required | 各面を構成する頂点インデックスのリスト |
| `faces_config` | `dict` | `{}` | 面 `Polygon` の構築パラメータ。デフォルトで `{"fill_opacity": 0.5, "shade_in_3d": True}` が注入されます |
| `graph_config` | `dict` | `{}` | 頂点 `Graph` の構築パラメータ。デフォルトで `{"vertex_type": Dot3D, "edge_config": {"stroke_opacity": 0}}` が注入されます |

> **戻り値**: なし(インスタンスを構築します)。 `.faces`(面の `VGroup` )と `.graph`(`Graph` )に直接アクセスでき、さらに `.layout` と `.edges` にもアクセスできます。

#### サンプル: `Polyhedron` のバリエーション

手書きの5頂点の四角錐(側面4面+底面1面)です。3番目の側面が黄色、頂点が赤に色付けされ、その後 `graph[4].animate` が頂点をドラッグします — updater が立体全体の変形を担います。

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolyhedronDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # 安全のための配線: animateはwin.playによって直接再生されます(実際にself.playを呼ぶのはmove_cameraのようなシーンメソッドだけです)
        title = Text("03-polyhedron", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        pyramid = Polyhedron(
            vertex_coords=[[1, 1, 0], [1, -1, 0], [-1, -1, 0], [-1, 1, 0], [0, 0, 2]],   # 底面の頂点4つ + 頂点1つ
            faces_list=[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 1, 2, 3]],   # 側面4つ + 底面1つ
            faces_config={"fill_opacity": 0.6, "fill_color": BLUE},   # 面の設定: 半透明の青
        )
        pyramid.shift(LEFT * 2)   # 変形の余地を残すために全体を左に移動
        pyramid.faces[2].set_color(YELLOW)   # 3番目の面(側面)の色を変更
        pyramid.graph[4].set_color(RED)   # 頂点(最上部)の色を赤にする
        print("faces:", len(pyramid.faces), "vertices:", len(pyramid.graph))   # コンソールで構造を確認
        tag = Text("faces[2] / graph[4]", font_size=24, color=GREY_B).next_to(pyramid, DOWN, buff=1.0)
        self.add(pyramid)
        self.add_fixed_in_frame_mobjects(tag)
        tag.move_to([0, -3.1, 0])
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 斜めからの視点を設定
        win.play(Wait(1.5))   # 色付きの面と頂点を見るために1.5秒停止
        win.play(pyramid.graph[4].animate.shift(DOWN + RIGHT * 0.5), run_time=1.7)   # 頂点をドラッグ: updaterが立体全体を変形させる
        win.play(Wait(1.6))   # 1.6秒停止して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 最初に頂点テーブルと面テーブルから半透明の青い四角錐を構築し、変形の余地を残すために左に移動します。`faces[2]` を黄色、`graph[4]`(頂点)を赤に色付けし、面と頂点の数を出力して構造を確認します。斜めからの視点で1.5秒停止した後、`graph[4].animate.shift(...)` が頂点を右下に1.7秒間ドラッグします — 面が updater を介して頂点に追従するため、ピラミッド全体がリアルタイムで斜円錐に崩れます。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-polyhedron.mp4" controls width="560"></video>

> 注意:
>
> - **2026-10-17 にテスト済み**: `graph[4].animate.shift(...)` のような `.animate` アニメーションは `_AnimationBuilder` によって構築され、`win.play(builder)` で直接再生されます。**`self.play` へのコールバックは行いません** — 最初の行の `self.play = win.play` は安全のための配線です(実際に `self.play` を呼ぶのは `move_camera` のようなシーンメソッドで、このサンプルでは使用していません)。
> - `faces_list` のインデックスは `vertex_coords` の順序を参照します。間違えると自己交差した壊れた面になります。
> - `fill_color` は `set_color` の落とし穴ではなく、`faces_config`(`Polygon` のパラメータ)を通じて指定します。

## Tetrahedron / Octahedron / Icosahedron / Dodecahedron

```python
Tetrahedron(edge_length: float = 1, **kwargs)
Octahedron(edge_length: float = 1, **kwargs)
Icosahedron(edge_length: float = 1, **kwargs)
Dodecahedron(edge_length: float = 1, **kwargs)
```

4つのプラトン立体(面数4/8/20/12)であり、すべて `Polyhedron` のプリセットです。同様に `.graph` / `.faces` へのアクセスと頂点の変形をサポートします。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `edge_length` | `float` | `1` | 辺の長さ |
| `**kwargs` | `Any` | — | `Polyhedron` に転送されます(`faces_config`、`graph_config`、…) |

#### サンプル: 4つのプラトン立体

四面体/八面体/二十面体/十二面体を一列に並べ、八面体の1つの頂点を赤、1つの面を黄色に色付けし、90°回転させて4つの形状を表示します。

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlatonicDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # move_cameraは内部的にself.playを呼ぶので、最初にウィンドウに配線します
        title = Text("03-platonic", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        solids = VGroup(
            Tetrahedron(edge_length=1),      # 4面の四面体
            Octahedron(edge_length=1),       # 8面の八面体
            Icosahedron(edge_length=0.9),    # 20面の二十面体
            Dodecahedron(edge_length=0.7),   # 12面の十二面体
        ).arrange(RIGHT, buff=1.2)   # 左から右へ一列に並べる
        solids.to_edge(DOWN, buff=1.4)   # タイトルのためのスペースを残すために少し下げる
        octa = solids[1]   # 属性アクセスのデモのために八面体を取る
        octa.graph[0].set_color(RED)   # 1つの頂点に色を付ける(graphは頂点のGraph)
        octa.faces[2].set_color(YELLOW)   # 1つの面に色を付ける(facesは面のVGroup)
        tag = Text("tetra / octa / icosa / dodeca", font_size=24, color=GREY_B).next_to(solids, DOWN, buff=1.0)
        self.add(solids)   #add the four solids to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # 斜めからの視点を設定
        win.play(Wait(1.5))   # 4つの立体を見るために1.5秒停止
        self.move_camera(theta=-120 * DEGREES, run_time=2.3)   # 90°の軌道回転をアニメーション
        win.play(Wait(1.6))   # 1.6秒停止して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 4つのプラトン立体を、辺の長さを短くしながらフレーム下部に一列に配置し、地面ラベルを追加します。次に2番目(八面体)を取って構造アクセスのデモを行います — `graph[0]` は赤、`faces[2]` は黄色に色付けされます。斜めからの視点で1.5秒停止した後、90°回転し、二十面体のほぼ球形の形状と、回転に伴う十二面体の大きな五角形の面の陰影の変化を示します。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-platonic.mp4" controls width="560"></video>

> 注意: 同じ `edge_length` の場合、4つの立体は視覚的なサイズが大きく異なります(頂点数が異なるため)。そのため、サンプルではバランスを保つために長さを短くしています。`graph` は `Graph`、`faces` は `VGroup` で、整数インデックスでアクセスします。頂点はデフォルトで `Dot3D`、辺はデフォルトでストロークがありません(`stroke_opacity: 0`)。そのため、色付けは点と面にのみ表示されます。

## ConvexHull3D

```python
ConvexHull3D(*points: Point3D, tolerance: float = 1e-5, **kwargs)
```

3D点の集合が与えられると、凸包を `Polyhedron`(頂点+面+辺がすべて計算されます)として自動的に計算し、散在する点によって囲まれる形状を可視化します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*points` | `Point3D` | required | 凸包に参加する点(位置引数であり、リストではありません) |
| `tolerance` | `float` | `1e-5` | quickhull の数値許容誤差 |
| `**kwargs` | `Any` | — | `Polyhedron` に転送されます(`faces_config`、`graph_config`、…) |

#### サンプル: `ConvexHull3D` が凸包を計算

6つの散在する点(小さな赤い球でマーク)を、半透明の緑の凸包で自動的に包み、90°回転させて包絡面を表示します。

```python
from real_time_manim import (
    ThreeDScene, Polyhedron, Tetrahedron, Octahedron, Icosahedron,
    Dodecahedron, ConvexHull3D, VGroup, Dot3D, Text,
    BLUE, GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, LEFT, RIGHT, DEGREES,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class HullDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # move_cameraは内部的にself.playを呼ぶので、最初にウィンドウに配線します
        title = Text("03-hull", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        pts = [[1.9, 0.4, -1.5], [-0.9, 1.2, 0.6], [0.4, 0.4, -1.8],   # 6つの3D点
               [-1.5, -0.8, -0.5], [0.8, -1.4, 0.9], [-0.2, 0.1, 2.0]]
        hull = ConvexHull3D(*pts, faces_config={"fill_opacity": 0.4, "fill_color": GREEN})   # 凸包を多面体として自動計算
        dots = VGroup(*[Dot3D(p, radius=0.08, color=RED) for p in pts])   # 元の点を小さな赤い球でマーク
        tag = Text("ConvexHull3D(*points)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(hull, dots)   #add the hull and its points to the scene
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 斜めからの視点を設定
        win.play(Wait(1.5))   # 凸包の包絡面を見るために1.5秒停止
        self.move_camera(theta=-135 * DEGREES, run_time=2.3)   # 90°の軌道回転をアニメーション
        win.play(Wait(1.6))   # 1.6秒停止して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 空間に6つの点を散在させ、小さな赤い球でマークします。`ConvexHull3D(*pts)` は1ステップでそれらすべてを包む凸包を計算します(半透明の緑で、内部の赤い点が見えます)。さらに地面ラベルを追加します。斜めからの視点で1.5秒停止した後、90°回転し、横から見ると凸包が最外点を「抱きしめて」膨らんでいるのがわかります。一方、内部の点は半透明の面の背後に包まれています。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/03-Polyhedra-hull.mp4" controls width="560"></video>

> 注意:
>
> - `ConvexHull3D` は位置引数を取ります(`ConvexHull3D(*pts)`)。単一のリストを渡さないでください。
> - 点が4つ未満の場合、またはすべての点が同一平面上にある場合、立体の凸包を計算できず退化します。点集合が数値的に悪条件でない限り、`tolerance` はデフォルトのままにしてください。

---

関連: [曲面](02-3D曲面-Surface-Sphere-Torus.md) · [3Dユーティリティ](04-3Dユーティリティ関数-three_d_utils.md)
