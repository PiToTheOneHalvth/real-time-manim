# ベクトル・幾何ユーティリティ (1): space_ops

`utils/space_ops.py` はベクトルの回転、角度、正規化、重心、複素数との相互変換などの幾何ユーティリティを提供します。すべて `from manim import ...` で利用できます。RTM は manim の実装を直接再利用しており、NumPy の計算はビット単位で同一です。

このページの3つのサンプルでは、ベクトルの軸回転、角度と重心、正多角形の頂点を使った靴紐公式（面積）を実演しています。すべて RTM でレンダリング済みです。残りの関数はページ後半の簡易表にまとめられています。

## 命名の落とし穴（最初に読んでください）

このソースには、他の Manim フォークやチュートリアルでよく見られる以下の名前は**存在しません**。直接呼び出さないでください。

| チュートリアルで見かけるかもしれない名前 | このバージョン (0.21.0) での正しい形 |
| --- | --- |
| `rotation_between_vectors(v1, v2)` | 自分で組み合わせる: `rotation_matrix(angle_between_vectors(v1, v2), np.cross(v1, v2))` |
| `angle_between(v1, v2)` | **`angle_between_vectors(v1, v2)`** |
| `get_unit_vector(v)` | `normalize(v)` (`space_ops.normalize`); `Line.get_unit_vector()` は2次元 `Line` のメソッド |
| `complex_to_vec3(z)` | **`complex_to_R3(z)`** |

## `rotate_vector` — 軸回りのベクトル回転

```python
rotate_vector(vector: Vector3DLike, angle: float, axis: Vector3DLike = OUT) -> Vector3D
```

`angle` ラジアンだけ `axis` 軸回りにベクトルを回転し、新しいベクトルを返します（元のベクトルは変更されません）。「角度による新しい位置の計算」の最も一般的なツールです。例: `rotate_vector(RIGHT, TAU/8)`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `vector` | `Vector3DLike` | 必須 | 回転させるベクトル（2次元は自動的に z=0 を補完。3次元を超えると `ValueError`） |
| `angle` | `float` | 必須 | 回転角（ラジアン、反時計回りが正） |
| `axis` | `Vector3DLike` | `OUT` | 回転軸 |

> **戻り値**: `Vector3D` (`np.ndarray`)。

#### サンプル: 同じベクトルを45°と90°回転

`RIGHT` から始めて灰色の矢印を描きます。`rotate_vector(RIGHT, PI / 4)` は黄色の45°矢印を、`rotate_vector(RIGHT, PI / 2)` は緑の90°矢印を返します（ちょうど `UP` に一致）。2つの弧が回転角を示します。

```python
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class RotateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前の manim ウィンドウを「win」という名前の RTM ウィンドウにバインド
        title = Text("04-rotate_vector", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        o = Dot(ORIGIN, radius=0.06, color=WHITE)   #座標原点
        v0 = Vector(2.4 * RIGHT, color=GREY_B)   #基底ベクトル: RIGHT そのもの
        l0 = Text("RIGHT", font_size=18, color=GREY_B).next_to(v0.get_end(), DOWN, buff=0.2)
        win.play(FadeIn(o), Create(v0), FadeIn(l0), run_time=1.3)   #まず基底の矢印を描画

        v45 = Vector(2.4 * rotate_vector(RIGHT, PI / 4), color=YELLOW)   #既定の軸 OUT で反時計回りに45°回転
        a45 = Arc(radius=1.2, start_angle=0, angle=PI / 4, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=5)   #0°から45°への弧
        l45 = Text("rotate(PI/4)", font_size=17, color=YELLOW).next_to(v45.get_end(), UR, buff=0.25)   #45° label (placed outside the arc)
        win.play(Create(a45), Create(v45), FadeIn(l45), run_time=1.3)   #45°回転の結果

        v90 = Vector(2.4 * rotate_vector(RIGHT, PI / 2), color=GREEN)   #90°回転: RIGHT は正確に UP になる
        a90 = Arc(radius=1.7, start_angle=0, angle=PI / 2, arc_center=ORIGIN,
                  color=GREEN, stroke_width=4)   #0°から90°への弧（より大きな掃引）
        l90 = Text("rotate(PI/2)", font_size=17, color=GREEN).next_to(v90.get_end(), UP, buff=0.2)   #90° label
        win.play(Create(a90), Create(v90), FadeIn(l90), run_time=1.3)   #90°回転の結果
        note = Text("rotate_vector(v, angle, axis=OUT) returns a new vector",
                    font_size=18, color=YELLOW).to_edge(DOWN)   #下部注記: 元のベクトルは変更されない
        win.play(FadeIn(note), run_time=0.8)   #注記をフェードイン
        win.play(Wait(1.6))   #1.6秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: 灰色の `RIGHT` 矢印が回転前のベクトル、黄色が45°の結果、緑が90°の結果です（`RIGHT` を90°回転すると正確に `UP`、真上を向きます）。2つの弧は半径が異なり重ならないため、`angle` がスクリーン法線 `OUT` 軸回りに反時計回りで測られることが明確です。回転後も元の `RIGHT` は無傷で、関数は**新しい**ベクトルを返します。

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-rotate.mp4" controls width="560"></video>

> 注意:
>
> - `angle` は**ラジアン**であり度ではありません（`45°` は `PI / 4` または `45 * DEGREES`）。
> - 「任意の軸回り」に回転するには第3引数 `axis` を渡します。3次元では `X_AXIS` / `Y_AXIS` を最もよく使います。
> - 行列形式が必要なら `rotation_matrix(angle, axis)` を使います。

## 角度、極角、中心: `angle_between_vectors` / `angle_of_vector` / `center_of_mass` / `midpoint`

| シグネチャ | 意味 |
| --- | --- |
| `angle_between_vectors(v1: np.ndarray, v2: np.ndarray) -> float` | 2つのベクトル間の角度。**常に `[0, π]` の範囲**（arctan2 の半角公式、数値的に安定） |
| `angle_of_vector(vector) -> float` | xy 平面に射影したベクトルの極角（`atan2`、`(-π, π]`）。`(2, n)` の点集合も受け付け、点ごとの角度配列を返す |
| `center_of_mass(points: PointNDLike_Array) -> PointND` | 点群の算術平均（等重みの重心） |
| `midpoint(point1, point2)` | 2点の中点（`center_of_mass([p1, p2])` の糖衣構文） |

#### サンプル: 2つのベクトル間の角度と不規則四角形の重心

右側に赤と青の2つのベクトルを描き、`angle_between_vectors` でその間の角度を測定し、弧で示します（値は横に表示）。左下では4つの点を順に結んで不規則四角形を作り、`center_of_mass` で金色の重心ドットを、底辺の `midpoint` で緑の中点をドロップします。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AngleCentroidDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前の manim ウィンドウを「win」という名前の RTM ウィンドウにバインド
        title = Text("04-angle_centroid", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        a = Vector([2.6, 0.9, 0], color=RED)   #ベクトル1
        b = Vector([1.1, 2.4, 0], color=BLUE)   #ベクトル2
        la = Text("v1", font_size=18, color=RED).next_to(a.get_end(), RIGHT, buff=0.15)
        lb = Text("v2", font_size=18, color=BLUE).next_to(b.get_end(), UP, buff=0.15)
        ang = angle_between_vectors(a.get_end(), b.get_end())   #2つのベクトル間の角度、常に [0, PI] の範囲
        aa, ab = angle_of_vector(a.get_end()), angle_of_vector(b.get_end())   #それぞれの極角。弧の配置に使用
        arc = Arc(radius=1.15, start_angle=aa, angle=ab - aa, arc_center=ORIGIN,
                  color=YELLOW, stroke_width=6)   #2つの矢印の間の弧
        lt = Text("%.3f rad" % ang, font_size=17, color=YELLOW).move_to([2.35, 1.55, 0])   #角度の値
        win.play(Create(a), FadeIn(la), run_time=1.0)   #まず v1 を描画
        win.play(Create(b), FadeIn(lb), run_time=1.0)   #次に v2 を描画
        win.play(Create(arc), FadeIn(lt), run_time=1.0)   #角度を測定

        pts = [np.array([-3.1, -1.0, 0]), np.array([-1.2, -2.0, 0]),   #左下の4つの点（不規則四角形）
               np.array([-0.7, 0.5, 0]), np.array([-2.9, 1.3, 0])]
        quad = Polygon(*pts, color=GREY_B, stroke_width=3)   #点を順に結んで四角形にする
        pdots = VGroup(*[Dot(p, radius=0.09, color=RED) for p in pts])   #4つの頂点
        com = center_of_mass(pts)   #重心 = 点の算術平均
        star = Dot(com, radius=0.12, color=GOLD)   #重心ドット
        lc = Text("center_of_mass", font_size=16, color=GOLD).next_to(quad, LEFT, buff=0.3)
        mid = midpoint(pts[0], pts[1])   #底辺の中点
        mdot = Dot(mid, radius=0.09, color=GREEN)
        lm = Text("midpoint", font_size=15, color=GREEN).next_to(mdot, DOWN, buff=0.5)
        win.play(Create(quad), FadeIn(pdots), run_time=1.3)   #不規則四角形を表示
        win.play(FadeIn(star), FadeIn(lc), run_time=0.9)   #重心マーカー
        win.play(FadeIn(mdot), FadeIn(lm), run_time=0.9)   #中点マーカー
        note = Text("angle_between_vectors -> [0, PI]", font_size=18, color=YELLOW).to_edge(DOWN)
        win.play(FadeIn(note), run_time=0.8)   #下部注記をフェードイン
        win.play(Wait(1.6))   #1.6秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: 右側の2つのベクトルを描いた後、`angle_between_vectors` がラジアン値を返します（画面上では `0.808 rad`、ラベルはベクトル間の隙間へ移動したので弧や `v1` ベクトル、ラベルを覆いません）。弧の開始角と終了角は `angle_of_vector` で各ベクトルの極角を測定して配置しています — 角度は最大 `[0, π]` なので順序は関係ありません。左下の4つの赤い点が不規則四角形に結ばれ、金色の `center_of_mass` は「重心」（4点の算術平均、ラベルは四角形の左側の隙間）に、緑の `midpoint` は底辺のちょうど中央（ラベルは図形の外、下へ移動）に位置します — 重心は不規則な形状でも機能します。

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-angle_centroid.mp4" controls width="560"></video>

> 注意:
>
> - これらの関数はすべて **numpy 配列**を受け取ります。`Vector` のような mobject の場合は、先に `.get_end()` で座標を取得してください。
> - `angle_of_vector` は xy 平面のみを見ます（z 成分は無視）。3次元の角度には常に `angle_between_vectors` を使ってください。

## 多角形: `regular_vertices` / `shoelace` / `shoelace_direction`

| シグネチャ | 意味 |
| --- | --- |
| `regular_vertices(n: int, *, radius: float = 1, start_angle: float \| None = None) -> tuple` | 半径 `radius` の円上に `n` 個の等間隔な頂点を生成し、`(頂点配列, 開始角)` を返す。`start_angle=None` の場合、偶数 `n` では0、奇数 `n` では90°から始まる |
| `shoelace(x_y) -> float` | **符号付き**面積の靴紐公式。`np.array` を渡す必要があり、実装は `np.trapezoid(y, x)`。**閉じる辺を自動追加しない**ので、閉じた多角形の場合は最初の点を自分で末尾に追加する |
| `shoelace_direction(x_y) -> str` | 巻き方向が `"CW"` か `"CCW"` か（上流の慣習: 正の面積 → `"CW"`） |

#### サンプル: 正五角形と時計回り正方形の面積

左側では `regular_vertices(5, radius=1.4, start_angle=PI / 2)` で五角形の頂点を取得して結びます。手動でループを閉じた後、`shoelace` が符号付き面積（表示は `-4.660`）、`shoelace_direction` が `CCW` を返します。右側では「左下 → 左上 → 右上 → 右下」の時計回り順の正方形が同様に `4.0` と `CW` を返します。頂点の順序を逆にすると面積の符号も反転します。

```python
import numpy as np
from real_time_manim import (
    Scene, Text, VGroup, Dot, Vector, Line, Arc, Polygon, Circle,
    BLUE, GREEN, RED, YELLOW, GREY_B, WHITE, PURPLE, GOLD, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UR, PI, TAU,
    rotate_vector, angle_between_vectors, angle_of_vector,
    center_of_mass, midpoint, regular_vertices, shoelace, shoelace_direction,
    FadeIn, Write, Create,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PolygonDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #「self」という名前の manim ウィンドウを「win」という名前の RTM ウィンドウにバインド
        title = Text("04-shoelace_regular_vertices", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=1.0)   #タイトルを書き出す

        verts, sa = regular_vertices(5, radius=1.4, start_angle=PI / 2)   #半径1.4の正五角形の頂点と開始角
        poly = Polygon(*verts, color=PURPLE, fill_opacity=0.3, stroke_width=5).shift([-2.3, -0.4, 0])   #左半分: 正五角形
        vdots = VGroup(*[Dot(v + np.array([-2.3, -0.4, 0]), radius=0.08, color=GOLD)
                         for v in verts])   #5つの頂点にドットを配置
        lv = Text("regular_vertices(n=5, radius=1.4)", font_size=15, color=GREY_B)
        lv.move_to([-2.3, 2.4, 0])   #左図のタイトル
        area = shoelace(np.array(list(verts) + [verts[0]]))   #靴紐公式: 符号付き面積（np.arrayを渡し、最初の点を追加して閉じる）
        dire = shoelace_direction(np.array(verts))   #巻き方向: "CW" か "CCW"
        la = Text("shoelace = %.3f" % area, font_size=16, color=PURPLE).move_to([-2.3, -2.35, 0])   #面積の値
        ld = Text("shoelace_direction = " + dire, font_size=16, color=YELLOW).move_to([-2.3, -2.8, 0])   #方向
        win.play(FadeIn(lv), Create(poly), FadeIn(vdots), run_time=1.6)   #五角形全体が現れる
        win.play(FadeIn(la), FadeIn(ld), run_time=1.0)   #面積と方向の行

        sq = [np.array([1.0, -1.0, 0]), np.array([1.0, 1.0, 0]),   #右半分: 時計回り順の正方形
              np.array([3.0, 1.0, 0]), np.array([3.0, -1.0, 0])]   #(左下 → 左上 → 右上 → 右下)
        sqp = Polygon(*sq, color=TEAL, fill_opacity=0.3, stroke_width=5)
        sqdots = VGroup(*[Dot(p, radius=0.08, color=GREEN) for p in sq])
        ls = Text("clockwise order (4 pts)", font_size=15, color=GREY_B).move_to([2.0, 2.4, 0])   #右図のタイトル
        sarea = shoelace(np.array(sq + [sq[0]]))   #時計回り順 + 最初の点で閉じる → 符号付き面積は正
        sdir = shoelace_direction(np.array(sq))
        lsa = Text("shoelace = %.1f" % sarea, font_size=16, color=TEAL).move_to([2.0, -2.35, 0])
        lsd = Text("shoelace_direction = " + sdir, font_size=16, color=YELLOW).move_to([2.0, -2.8, 0])
        win.play(Create(sqp), FadeIn(sqdots), FadeIn(ls), run_time=1.3)   #時計回り正方形
        win.play(FadeIn(lsa), FadeIn(lsd), run_time=1.0)   #その面積と方向
        note = Text("shoelace(np.array) + close the loop", font_size=18, color=YELLOW).to_edge(DOWN, buff=0.35)   #bottom note: must be closed, must be np.array
        win.play(FadeIn(note), run_time=0.8)   #下部注記をフェードイン
        win.play(Wait(1.6))   #1.6秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: 左側では `regular_vertices` が五角形の5つの頂点を生成し、それらを結んで最初の点を再度追加することで `shoelace` が全面積（`-4.660`、`½·n·r²·sin(2π/n)` のちょうど負の値）を計算します。右側では正方形の頂点を意図的に時計回り順にしているため、面積は正の `4.0` となり、`shoelace_direction` は `CW` と表示されます。2つの例を合わせると結論が得られます: 面積の**絶対値**が多角形の大きさで、**符号**は巻き方向によって決まります。両列の面積/方向の行は下の共通ベースラインに揃えられ、下部の注も安全な余白内に収まっているため、2つの `shoelace_direction` 行と注が重ならなくなりました。

<video src="../../en_US/08-Utilities/assets/RTM output/04-Vector-and-Geometry-Utilities-polygon.mp4" controls width="560"></video>

> 注意: サンプルでは両方の落とし穴を踏んでいます。
>
> - `shoelace` に素の Python `list` を渡すと `TypeError` が発生します（`np.array` である必要があります）。また**自動で閉じません**（最初の点を手動で末尾に追加する必要があります。そうしないと最後の辺の寄与が欠けます）。
> - `shoelace_direction` は符号のみを見るため、閉じる点を渡すかどうかは関係ありません。

## その他の `space_ops` 関数（簡易表）

回転行列、Z軸整列、複素数相互変換、低頻度ツールを含みます（引数と既定値はシグネチャと説明に織り込み済み）:

| シグネチャ | 意味 |
| --- | --- |
| `rotation_matrix(angle: float, axis: Vector3DLike, homogeneous: bool = False) -> np.ndarray` | 任意軸回りの3×3回転行列（scipy の `Rotation.from_rotvec` を使用）。`homogeneous=True` で4×4同次形式を返す。`axis` は最初に正規化される |
| `z_to_vector(vector: np.ndarray) -> np.ndarray` | `M @ [0,0,1] = normalize(vector)` となる SO(3) 行列 `M` を返す。「Zデフォルト」の面/円/錐を任意の方向に向ける。`Cube.generate_points` 内部で6つの面を配置するのに使用 |
| `normalize(vect, fall_back: np.ndarray \| None = None) -> np.ndarray` | 単位ベクトルに正規化。ゼロベクトルの場合は `fall_back`（既定はすべてゼロ）を返す |
| `compass_directions(n: int = 4, start_vect: np.ndarray = RIGHT) -> np.ndarray` | `start_vect` を `TAU/n` ずつ回転させ、`n` 個の等間隔な方向を返す（既定4 = 上、右、下、左） |
| `complex_to_R3(complex_num: complex) -> np.ndarray` | 複素数 → 3次元点: `complex_to_R3(1+1j)` → `[1, 1, 0]` |
| `R3_to_complex(point: Sequence[float]) -> np.ndarray` | 3次元点 → 複素数（最初の2成分のみ） |
| `complex_func_to_R3_func(complex_func) -> Callable` | 複素関数を3次元関数にラップし、`ParametricFunction`/`Surface` に直接渡せるようにする（`e^z`、`z²` のプロットに便利） |
| `norm_squared(v) -> float` | ベクトルの長さの2乗（平方根なし） |
| `cross(v1, v2) -> Vector3D` | 3次元外積（手書きの `np.cross`） |
| `rotation_about_z(angle) -> np.ndarray` | Z軸回りの3×3回転行列 |
| `rotation_matrix_transpose(angle, axis) -> np.ndarray` | 回転行列の転置（逆回転） |
| `rotation_matrix_from_quaternion(quat) -> np.ndarray` | 四元数 → 回転行列 |
| `rotation_matrix_transpose_from_quaternion(quat) -> list[np.ndarray]` | 四元数 → 転置回転行列 |
| `normalize_along_axis(array, axis) -> np.ndarray` | 指定軸に沿ったその場での正規化 |
| `quaternion_mult(*quats)` | 四元数のハミルトン積。引数なしは恒等 `[1,0,0,0]` を返す |
| `quaternion_from_angle_axis(angle, axis, axis_normalized=False)` | 角度+軸 → 四元数 |
| `angle_axis_from_quaternion(quaternion)` | 四元数 → `(angle, axis)` |
| `quaternion_conjugate(quaternion)` | 四元数共役（虚部を反転） |
| `get_unit_normal(v1, v2, tol=1e-6) -> Vector3D` | 2つのベクトルが張る平面の単位法線。縮退時は `DOWN` |
| `line_intersection(line1, line2) -> np.ndarray` | 2つの **xy 平面**直線（それぞれ2点で定義）の交点。平行線や z 成分があると例外 |
| `find_intersection(p0s, v0s, p1s, v1s, threshold=1e-5) -> list[Point3D]` | 2つの空間直線（または半直線）の最近接点。バッチ配列をサポート |
| `perpendicular_bisector(line, norm_vector=OUT) -> Sequence[np.ndarray]` | 2点直線の垂直二等分線の両端点（法線を指定可能） |
| `cartesian_to_spherical(vec) -> np.ndarray` | `[x,y,z]` → `[r, theta, phi]`（`theta` は方位角、`phi` は極角） |
| `spherical_to_cartesian(spherical) -> np.ndarray` | `[r, theta, phi]` → `[x,y,z]` |
| `get_winding_number(points) -> float` | 原点周りの多角形の回転数（1 = 原点を含む） |
| `cross2d(a, b)` | 2次元外積/行列式。`(n,2)` バッチをサポート |
| `thick_diagonal(dim, thickness=2) -> MatrixMN` | 帯状の0/1行列を生成（対角線付近が1） |
| `earclip_triangulation(verts, ring_ends) -> list` | 穴のある多角形の耳刈り三角形分割インデックス（内部アルゴリズム、塗り/メッシュ用） |

実演なし: `rotation_matrix` / `rotation_about_z` / `z_to_vector` / 四元数ファミリ / `normalize` / `norm_squared` / `cross` / `cross2d` などの純粋な numpy 行列関数 — 出力は数値または配列であり、回転サンプルや三角関数表とビット単位で対応し、独立した視覚的要素はありません。

`line_intersection` / `find_intersection` / `perpendicular_bisector` — 「2直線、1交点」と視覚的に同一で、値は座標から直接読み取れます。

`complex_to_R3` / `R3_to_complex` / `complex_func_to_R3_func` / `cartesian_to_spherical` / `spherical_to_cartesian` — 座標系の相互変換。「点はその場に留まる」と視覚的に等価です。

`quaternion_*` / `earclip_triangulation` / `thick_diagonal` — 内部アルゴリズムまたは低頻度ツールで、独立した視覚的意味はありません。

---

関連: [パスとシーケンスのユーティリティ](04b-パス変換とシーケンスユーティリティ-paths-simple_functions-iterables.md) | [方向と定数](03-方向と数学定数.md)
