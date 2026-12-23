# 3Dユーティリティ関数 (three_d_utils)

`mobject/three_d/three_d_utils.py` は、`VMobject` の開始/終了コーナー座標、グラデーションの開始/終了点、任意のアンカーにおける単位法線を抽出するモジュールレベルのユーティリティ関数群です。これらはすべて `from manim import ...` から直接インポートできます。

これらの関数は**単一の3D面**（1つの `VMobject`）に対してのみ意味があります。`Cube` や `Sphere` のような `VGroup` シェルを渡すと退化し（コーナーは `ORIGIN` に、法線は `UP` にフォールバックします）、まず `cube[i]` のような部分面を取り出してから問い合わせてください。

## 開始/終了コーナーとグラデーションの開始/終了点

```python
get_3d_vmob_start_corner(vmob: VMobject) -> Point3D
get_3d_vmob_end_corner(vmob: VMobject) -> Point3D
get_3d_vmob_gradient_start_and_end_points(vmob: VMobject) -> tuple[Point3D, Point3D]
get_3d_vmob_end_corner_index(vmob: VMobject) -> int
```

4つのコーナー/エンドポイント問い合わせ関数：開始コーナーの座標（`points` インデックスは常に0）と終了コーナーの座標（インデックス `((len(points)-1)//6)*3`）、そのインデックス自体、およびグラデーションの開始/終了点（これは `set_stroke`/`set_fill` グラデーションのための開始/終了コーナーに等しい）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | required | 問い合わせ対象の3Dベクトル面（単一面であり、`VGroup` シェルではない） |

> **戻り値**: 座標を返す関数は `Point3D` (`np.ndarray`) を返します。`get_3d_vmob_end_corner_index` は `int` のインデックスを返します。空の `vmob` に対しては、コーナー関数は `ORIGIN` を返します。また、常に0を返す `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` もあります。詳細はページ末尾の「デモ未実施」を参照してください。

#### サンプル: 開始/終了コーナーと法線マーカー

半透明の立方体から1つの面を取り出し、その開始コーナー（赤い球）と終了コーナー（黄色い球）をマークし、グラデーションの端点と開始/終了の法線をコンソールに出力します。

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CornersDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成する
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        self.play = win.play   # move_cameraは内部でself.playを呼び出すため、まずウィンドウに接続する
        title = Text("04-corners", font_size=34, color=YELLOW).to_edge(UP)   # サンプルのタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定する
        cube = Cube(side_length=2, fill_opacity=0.35, stroke_width=3)   # 半透明の立方体
        face = cube[0]   # 1つの面を取り出す（単一のVMobject。これらの関数はそれに対してのみ意味を持つ）
        p0 = get_3d_vmob_start_corner(face)   # 開始コーナーの座標（インデックスは常に0）
        p1 = get_3d_vmob_end_corner(face)   # 終了コーナーの座標
        g0, g1 = get_3d_vmob_gradient_start_and_end_points(face)   # グラデーションの開始/終了点 = 開始/終了コーナー
        n0 = get_3d_vmob_start_corner_unit_normal(face)   # 開始コーナーでの単位法線
        n1 = get_3d_vmob_end_corner_unit_normal(face)   # 終了コーナーでの単位法線
        print("start:", p0, " end idx:", get_3d_vmob_end_corner_index(face), "->", p1)   # 問い合わせ結果をコンソールに出力する
        print("gradient:", g0, g1)   # グラデーションの開始/終了点は開始/終了コーナーに過ぎない
        print("normals:", n0, n1)   # 開始/終了コーナーでの単位法線
        d0 = Dot3D(p0, radius=0.09, color=RED)   # 赤い球が開始コーナーを示す
        d1 = Dot3D(p1, radius=0.09, color=YELLOW)   # 黄色い球が終了コーナーを示す
        a0 = Arrow3D(p0, p0 + 0.8 * n0, color=GREEN, thickness=0.05)   # 開始コーナーでの法線矢印
        a1 = Arrow3D(p1, p1 + 0.8 * n1, color=GREEN, thickness=0.05)   # 終了コーナーでの法線矢印
        tag = Text("corners(red/yellow) normals(green)", font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(cube, d0, d1, a0, a1)   #add the cube, corner markers and normal arrows
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 斜めからの視点を設定する
        win.play(Wait(1.5))   # 1.5秒停止してマーカーを見る
        self.move_camera(theta=-135 * DEGREES, run_time=2.0)   # 90°の軌道移動をアニメーションする
        win.play(Wait(1.6))   # 1.6秒停止して終了する
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 半透明の立方体を作成し、`cube[0]` で最初の面（単一の `VMobject`）を取り出し、開始コーナー `p0`、終了コーナー `p1`、グラデーションの開始/終了点、開始/終了の単位法線を取得し、コンソールに出力します。

画面上では、赤い球が開始コーナー、黄色い球が終了コーナーを示し、各コーナーから法線方向に緑の矢印が描かれます。90°軌道移動すると、2本の法線矢印が常に面から垂直に外側を向いているのがわかります。これが「面ローカル法線」の直感的な意味です。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-corners.mp4" controls width="560"></video>

> 注意:
>
> - コンソール出力の `end idx: 6` — 終了コーナーインデックスは `points` 配列に対して計算されます（`((len-1)//6)*3`）。面や頂点の番号ではないので、`faces[6]` として使用しないでください。
> - グラデーションの開始/終了点が返す2つの座標は、まさに開始/終了コーナーです（`g0 == p0`）。これは「開始→終了方向に沿ったグラデーションシェーディング」のようなインターフェースのために用意された便宜的なエントリです。

## 単位法線の問い合わせ

```python
get_3d_vmob_unit_normal(vmob: VMobject, point_index: int) -> Vector3D
get_3d_vmob_start_corner_unit_normal(vmob: VMobject) -> Vector3D
get_3d_vmob_end_corner_unit_normal(vmob: VMobject) -> Vector3D
```

アンカーインデックスによって任意の位置の単位法線を取得します。2つの開始/終了ラッパーは、常に0 / 終了コーナーインデックスを渡すのと同等です。法線はその点での面の3Dシェーディング法線から取得され、`vmob` が空の場合は `UP` にフォールバックします。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vmob` | `VMobject` | required | 問い合わせ対象の単一の3D面 |
| `point_index` | `int` | required (only `get_3d_vmob_unit_normal`) | `points` 配列内のアンカーのインデックス |

> **戻り値**: `Vector3D`（単位方向ベクトル、`np.ndarray`）。

#### サンプル: アンカーインデックスでの `get_3d_vmob_unit_normal`

立方体の側面から開始 / 中間 / 終了の3つのアンカーを取り出し、それぞれ面に垂直な緑の法線矢印を描きます。

```python
from real_time_manim import (
    ThreeDScene, Cube, VGroup, Dot3D, Arrow3D, Text,
    GREEN, GREY_B, RED, YELLOW,
    UP, DOWN, DEGREES,
    get_3d_vmob_start_corner, get_3d_vmob_end_corner,
    get_3d_vmob_end_corner_index,
    get_3d_vmob_gradient_start_and_end_points,
    get_3d_vmob_start_corner_unit_normal, get_3d_vmob_end_corner_unit_normal,
    get_3d_vmob_unit_normal,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FaceNormalsDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成する
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        self.play = win.play   # move_cameraは内部でself.playを呼び出すため、まずウィンドウに接続する
        title = Text("04-face_normals", font_size=34, color=YELLOW).to_edge(UP)   # サンプルのタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定する
        face = Cube(side_length=2)[1]   # 別の面（側面）を使用して複数のアンカーをサンプリングする
        end_idx = get_3d_vmob_end_corner_index(face)   # points内の終了コーナーのインデックス
        idxs = [0, end_idx // 2, end_idx]   # 3つのアンカー：開始 / 中間 / 終了
        arrows = VGroup()
        for i in idxs:   # 各アンカーに法線矢印を描画する
            p = face.points[i]   # アンカー座標
            n = get_3d_vmob_unit_normal(face, i)   # アンカーインデックスで単位法線を取得する
            arrows.add(Arrow3D(p, p + 0.7 * n, color=GREEN, thickness=0.05))
        tag = Text("normals at idx 0 / %d / %d" % (end_idx // 2, end_idx),   # 3つのインデックスをラベルに入れる
                   font_size=24, color=GREY_B).to_edge(DOWN)
        self.add(face, arrows)   #add this face and three arrows (do not need the whole cube)
        self.add_fixed_in_frame_mobjects(tag)   #pin labels to the screen: no tilt, never hidden by solids
        tag.move_to([0, -3.1, 0])   #bottom centre
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 斜めからの視点を設定する
        win.play(Wait(1.5))   # 1.5秒停止して3本の法線矢印を見る
        self.move_camera(theta=-120 * DEGREES, run_time=2.0)   # 90°の軌道移動をアニメーションする
        win.play(Wait(1.6))   # 1.6秒停止して終了する
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 立方体の側面を1つだけ取り出し（立方体全体は使わず）、`get_3d_vmob_end_corner_index` を使って終了コーナーのインデックスを計算し、開始 / 中間 / 終了のアンカーを取り出し、それぞれの単位法線を取得して緑の矢印を描画し、3つのインデックスをラベルに表示します。3本の矢印はすべて同じ平面に垂直で同じ向きを向いています。側面へ90°軌道移動すると、それらが本当に「面に取り付けられて」一緒に回転することが確認できます。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/04-3D-Utilities-face_normals.mp4" controls width="560"></video>

> 注意:
>
> - `face.points[i]` のインデックスと `get_3d_vmob_unit_normal` の `point_index` は同じ `points` 配列のインデックスです。範囲外や奇数インデックス（ベジェ制御点）は幾何学的に意味のない法線を返す可能性があります。
> - 1つの平面上の面では、開始/中間/終了の法線はほぼ同一です（平面の法線は一定）。法線が変化するのを見るには曲面の面が必要です。

デモ未実施:

- `get_3d_vmob_start_corner_index(vmob) -> Literal[0]` — 常に `0` を返します。変化するパラメータも変化するフレームもありません。コンソールでも単一の0が表示されるだけなので、動画にする価値はありません。
- この関数群は純粋な計算です（`VMobject` を入力し、`ndarray` を返します）。フレーム内の赤/黄色の球や緑の矢印は、その戻り値を描画した結果です。関数自体はレンダリングに関与しません。
- `Cube` や `Sphere` 全体のような `VGroup` シェルに直接呼び出すと退化します。`VGroup` は独自の `points` を持たないため、コーナーは `ORIGIN`、法線は `UP` にフォールバックします。サンプルと同様に、まず `cube[i]` のような単一面を取り出す必要があります。

---

関連: [多面体](03-多面体-Polyhedron-ファミリーと凸包.md) · [曲面](02-3D曲面-Surface-Sphere-Torus.md)
