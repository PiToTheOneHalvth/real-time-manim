# 測定：サイズと位置の読み取り

バウンディングボックスのサイズと各種クリティカルポイントの座標の読み取り — 配置・整列・アップデータ作成の基礎。これらはすべて読み取り専用のクエリで（`width` などの3つのプロパティを除く）、オブジェクトの状態を変更しない。

## パラメータ

### width / height / depth（プロパティ、読み書き可能）

```python
mob.width / mob.height / mob.depth -> float
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| （読み取り） | `float` | — | バウンディングボックスの幅 / 高さ / 奥行きを返す。`depth` は平面オブジェクトでは `0` |
| （代入） | `float` | — | 代入は `scale_to_fit_width(...)` などと同等 — 目標サイズへの**均一**スケール。文は何も返さない |

> **返り値**: 読み取りは `float` を返す。「歪みなく幅を x にする」には `stretch_to_fit_width` を使う（[04b-Scaling-Rotation-and-Stretching-Advanced](04b-Scaling-Rotation-and-Stretching-Advanced.md) 参照）。

#### サンプル：読み取りと代入

4×2 の長方形：最初に3つのサイズを表示し、次に `width` に 2.0 を代入（高さは均一にスケールされて 1.0）、さらに `height` に 3.0 を代入（幅は均一にスケールされて 6.0）。

```python
from real_time_manim import Scene, Rectangle, \
    BLUE
from real_time_manim.vulkan_bind import MLWindow, Wait

class SizeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という RTM ウィンドウにバインド
        rect = Rectangle(width=4.0, height=2.0, color=BLUE, fill_opacity=0.4)   # 4×2 の長方形
        self.add(rect)   # シーンに追加
        print("initial: width =", rect.width, "height =", rect.height, "depth =", rect.depth)   # 4.0 2.0 0.0
        win.play(rect.animate.set(width=2.0), run_time=0.6)   # "width" への代入 = 均一スケール
        print("after width=2.0: width =", rect.width, "height =", rect.height)   # 2.0 1.0: 高さも均一にスケール
        win.play(rect.animate.set(height=3.0), run_time=0.6)   # "height" への代入: 均一スケールアップ
        print("after height=3.0: width =", rect.width, "height =", rect.height)   # 6.0 3.0
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 4×2 の長方形が画面に表示され、まず `width=4.0 height=2.0 depth=0.0` と出力。`set(width=2.0)` を再生すると幅が 2 になる — 高さは**均一に**スケールされて 1.0 になるため、アスペクト比は変わらない。続いて `set(height=3.0)` を再生すると幅も一緒に 6.0 に伸びる。2つのコンソール行が「代入は均一スケール」の証拠。

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-size.mp4" controls width="560"></video>

> 注意: プロパティへの代入は**均一**スケール（内部的に `scale_to_fit_*` を通る）。高さを変えずに幅だけ広げるには `stretch_to_fit_width` または `stretch` を使う。読み取りは常にバウンディングボックスのサイズを返す — `Text` は行間スペースも含めて測定するため、ぴったりしたレイアウトでは注意。

### get_center / get_top / get_bottom / get_left / get_right

```python
def get_center() -> Point3D
def get_top() -> Point3D   # get_bottom / get_left / get_right も同じ形
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| （すべて引数を取らない） | — | — | — |

> **返り値**: `np.ndarray`、形状 `(3,)`。バウンディングボックスの中心と4つの辺の中点の座標をそれぞれ返す。ぴったり配置するには `next_to(..., UP, buff=0)` と組み合わせる。

#### サンプル：中心と4つの辺の中点のマーキング

2.4×2.4 の正方形。5つの赤い点が `get_center` / `get_top` / `get_bottom` / `get_left` / `get_right` の位置を示し、座標も出力する。

```python
from real_time_manim import Scene, VGroup, Square, Dot, \
    BLUE, RED, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class EdgesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という RTM ウィンドウにバインド
        sq = Square(color=BLUE, side_length=2.4, fill_opacity=0.4)   # 2.4×2.4 の正方形
        self.add(sq)   # シーンに追加
        marks = VGroup()   # クリティカルポイントのマーカー
        for name, p in (
            ("center", sq.get_center()),
            ("top", sq.get_top()),
            ("bottom", sq.get_bottom()),
            ("left", sq.get_left()),
            ("right", sq.get_right()),
        ):   # 中心と4つの辺の中点
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # クリティカルポイントに赤い点を置く
            print(name, "=", p.round(2))   # 座標を出力して確認
        self.add(marks)   # マーカーをシーンに追加
        win.play(FadeIn(marks), run_time=0.5)   # 5つの赤い点をフェードイン
        win.play(Wait(0.5))   # 0.5秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 2.4×2.4 の正方形の5つのクリティカルポイント（中央、上辺の中点、下辺の中点、左辺の中点、右辺の中点）に赤い点を落とす — どのメソッドがどの位置を返すかが一目で分かる。コンソールには座標も出力され（例: `top = [0. 1.2 0.]`）、フレームが確認できる。

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-edges.mp4" controls width="560"></video>

> 注意: これらは**バウンディングボックス**の辺の中点であり、形状の輪郭上の点ではない — 円の `get_top()` は最上部の接点で問題ないが、角度の付いた線の `get_left()` はボックスの左中点であり、線の左端点ではない（端点には `get_start` / `get_end` を使う。[11b-Misc-APIs](11b-Misc-APIs.md) 参照）。

### get_x / get_y / get_z / get_coord / get_corner / get_edge_center / get_critical_point

```python
def get_x(direction: Vector3DLike = ORIGIN) -> float   # get_y / get_z も同じ形
def get_coord(dim: int, direction: Vector3DLike = ORIGIN) -> float
def get_corner(direction: Vector3DLike) -> Point3D
def get_edge_center(direction: Vector3DLike) -> Point3D
def get_critical_point(direction: Vector3DLike) -> Point3D
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `direction` | ベクトル | `ORIGIN`（`get_corner` などでは必須） | 成分の**符号**がクリティカルポイントを選択（ゼロ成分は中央値を取る）。例: `UR`=右上隅、`DOWN`=下辺の中点 |
| `dim` | `int` | — | **のみ** `0`=x、`1`=y、`2`=z（`get_coord` のみ） |

> **返り値**: `get_x` / `get_y` / `get_z` / `get_coord` は `float` を返し、残り3つは `np.ndarray` を返す。`get_corner` / `get_edge_center` は `get_critical_point` の意味的なエイリアス（実装は同じ）。`get_coord` は `get_x` / `get_y` / `get_z` の一般版。`get_x()` のような単一成分の読み取りはアップデータを書く際に最もよく使う。

#### サンプル：単一座標とコーナー点の読み取り

右に 1.5 移動した正方形：`get_x` / `get_x(LEFT)` / `get_y` / `get_z` / `get_coord` を出力し、`get_corner(UR)` / `get_edge_center(DOWN)` / `get_critical_point(LEFT)` に赤い点を落とす。

```python
from real_time_manim import Scene, VGroup, Square, Dot, \
    GREEN, RED, UR, DOWN, LEFT, RIGHT, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class CoordsGetDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という RTM ウィンドウにバインド
        sq = Square(color=GREEN, side_length=2.0).shift(RIGHT * 1.5)   # 右に 1.5 移動した正方形
        self.add(sq)   # シーンに追加
        print("get_x =", sq.get_x(), "| get_x(LEFT) =", sq.get_x(direction=LEFT))   # 1.5 0.5
        print("get_y =", sq.get_y(), "| get_z =", sq.get_z())   # 0.0 0.0
        print("get_coord(0, UR) =", sq.get_coord(0, UR))   # UR 隅の x
        marks = VGroup()   # クリティカルポイントのマーカー
        for name, p in (
            ("corner(UR)", sq.get_corner(UR)),
            ("edge_center(DOWN)", sq.get_edge_center(DOWN)),
            ("critical_point(LEFT)", sq.get_critical_point(LEFT)),
        ):   # コーナー / 辺の中点 / 一般クリティカルポイント
            marks.add(Dot(color=RED, radius=0.08).move_to(p))   # クリティカルポイントに赤い点を置く
            print(name, "=", p.round(2))   # 座標を出力して確認
        self.add(marks)   # マーカーをシーンに追加
        win.play(FadeIn(marks), run_time=0.5)   # 赤い点をフェードイン
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 辺の長さ 2 の正方形を右に 1.5 移動すると、中心は x=1.5、左辺は x=0.5 になる — 引数なしの `get_x()` は中心を読み、`get_x(direction=LEFT)` は左辺を読む。これは `set_x(..., direction=...)` の読み取り版。次に3つの赤い点が右上隅、下辺の中点、左辺の中点に置かれ、`get_corner` / `get_edge_center` / `get_critical_point` がそれぞれ機能する。`get_coord(0, UR)` は `get_x(UR)` と同等で、検証のために出力される。

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-coords.mp4" controls width="560"></video>

> 注意: `direction` は符号のみを見て、大きさは見ない。`UR` と `UP + RIGHT` は同じ意味。`get_critical_point` は基盤となる一般版で、`get_corner` / `get_edge_center` は覚えやすいエイリアスに過ぎず、性能差はない。`get_z` は平面オブジェクトでは常に 0 で、3D シーンでのみ有用。

### length_over_dim / get_all_points

```python
def length_over_dim(dim: int) -> float
def get_all_points() -> Point3D_Array
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `dim` | `int` | — | **のみ** `0` 幅、`1` 高さ、`2` 奥行き |

> **返り値**: `length_over_dim` はその次元に沿った長さ（`width` / `height` の基盤実装）を返し、空のオブジェクトでは `0` を返す。`get_all_points` は形状 `(N, 3)` の配列 — 自身と**すべての子孫**の頂点を深さ優先で連結したもの。重複する場合もある。

#### サンプル：次元の長さと点群

半径 1.2 の円：3つの次元の長さ（2.4 / 2.4 / 0.0）を出力し、`get_all_points()` の32個の頂点それぞれに小さな赤い点を置く — ベジェ制御点の分布が一目で分かる。

```python
from real_time_manim import Scene, VGroup, Circle, Dot, \
    YELLOW, RED, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class MeasurePointsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という RTM ウィンドウにバインド
        circ = Circle(radius=1.2, color=YELLOW)   # 半径 1.2 の円
        self.add(circ)   # シーンに追加
        print("length_over_dim(0/1/2) =", [float(circ.length_over_dim(i)) for i in range(3)])   # 2.4 2.4 0.0
        pts = circ.get_all_points()   # 自身と全子孫の頂点
        print("get_all_points =", pts.shape)   # (32, 3)
        cloud = VGroup(*[Dot(color=RED, radius=0.03).move_to(p) for p in pts])   # 各頂点に小さな赤い点
        self.add(cloud)   # 点群をシーンに追加
        win.play(FadeIn(cloud), run_time=0.6)   # 点群をフェードイン: ベジェ制御点
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 半径 1.2 の円に対して、`length_over_dim` は3次元で幅 2.4、高さ 2.4、奥行き 0.0（平面オブジェクト）。`get_all_points()` は円の32個のベジェ制御点（形状 `(32, 3)`）をすべて取り出し、それぞれに小さな赤い点を置く — 画面上ではアンカーが円上にあり、ハンドルがその少し外側にあるのが見え、これが「頂点」の実際の意味。

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-points.mp4" controls width="560"></video>

> 注意: `get_all_points` は**ファミリーツリー全体**（子を含む）の頂点を連結するため、深くネストされたオブジェクトでは N が大きくなる。サイズを測るだけなら、配列からバウンディングボックスを計算するのではなく `width` / `length_over_dim` を使うこと。制御点 ≠ ストローク上の点。曲線上の位置を得るには `point_from_proportion` を使う（[11b-Misc-APIs](11b-Misc-APIs.md) 参照）。

### 重心、境界点ファミリー、低レベル統計

```python
def get_center_of_mass() -> Point3D   # 頂点平均
def get_midpoint() -> Point3D          # パスの50%地点
def get_boundary_point(direction: Vector3DLike) -> Point3D
def get_zenith() / get_nadir() -> Point3D   # 3Dでの OUT / IN 面の中心
def get_z_index_reference_point() -> Point3D
def get_points_defining_boundary() -> Point3D_Array
def get_merged_array(array_attr: str) -> np.ndarray
def get_extremum_along_dim(points=None, dim=0, key=0) -> float
def reduce_across_dimension(reduce_func, dim) -> float | None
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `direction` | ベクトル | — | `get_boundary_point` のみ: その方向に最も遠い頂点 |
| `array_attr` | `str` | — | 属性名の文字列。例: `"points"`。ファミリーツリー全体でその配列を連結 |
| `points` | 点配列または `None` | `None` | 使用する点集合。`None` は自身の点を使用 |
| `dim` | `int` | `0` | 次元 |
| `key` | `int` | `0` | `1` 最大、`-1` 最小、`0` 中央値 |
| `reduce_func` | 呼び出し可能 | — | 削減関数。例: `max` |

> **返り値**: 最初のいくつかは `np.ndarray` を返す（`get_midpoint` は `point_from_proportion(0.5)` と同等）。`get_points_defining_boundary` は基本クラスでは `get_all_points` と同じだが、`VMobject` ファミリーでは輪郭サンプル点のみを取る（円では合計32に対して16）。`get_extremum_along_dim` / `reduce_across_dimension` は `float` を返す（空のオブジェクトでは `None`）。**ほとんどのユーザーはこれらを直接呼ぶ必要はない**（`get_top` / `length_over_dim` がすでにラップしている）。

#### サンプル：重心、境界点、統計

半径 1.4 の円：5つの赤い点が頂点平均、パス中点、UR 方向の最遠点、天頂、ソート基準点を示す。その後 `get_extremum_along_dim` / `reduce_across_dimension` / `get_merged_array` / `get_points_defining_boundary` の値がコンソールに出力される。

```python
from real_time_manim import Scene, VGroup, Circle, Dot, \
    BLUE, RED, UR, FadeIn
from real_time_manim.vulkan_bind import MLWindow, Wait

class StatsDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という RTM ウィンドウにバインド
        c = Circle(radius=1.4, color=BLUE)   # 半径 1.4 の円
        self.add(c)   # シーンに追加
        marks = VGroup()   # クリティカルポイントのマーカー
        for name, p in (
            ("center_of_mass", c.get_center_of_mass()),
            ("midpoint", c.get_midpoint()),
            ("boundary_point(UR)", c.get_boundary_point(UR)),
            ("zenith", c.get_zenith()),
            ("z_index_ref", c.get_z_index_reference_point()),
        ):   # 重心と境界点ファミリー（平面オブジェクトの天頂は中心に落ちる）
            marks.add(Dot(color=RED, radius=0.07).move_to(p))   # クリティカルポイントに赤い点を置く
            print(name, "=", p.round(2))   # 座標を出力して確認
        self.add(marks)   # マーカーをシーンに追加
        print("get_extremum_along_dim(key=1/-1) =", c.get_extremum_along_dim(dim=0, key=1), c.get_extremum_along_dim(dim=0, key=-1))   # 右端 / 左端の x
        print("reduce_across_dimension(max, 0) =", c.reduce_across_dimension(max, 0))   # x に対して max で削減
        print("get_merged_array('points') =", c.get_merged_array("points").shape)   # ファミリーの頂点の連結
        print("get_points_defining_boundary =", c.get_points_defining_boundary().shape)   # 輪郭サンプル点
        win.play(FadeIn(marks), run_time=0.5)   # 赤い点をフェードイン
        win.play(Wait(0.4))   # 0.4秒停止
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 半径 1.4 の円に5つの赤い点を落とす — `get_center_of_mass`（頂点平均、円の中心に落ちる）、`get_midpoint`（パスの50%地点、**円周上**に落ちる。前者とは異なる！）、`get_boundary_point(UR)`（UR 方向に最も遠い頂点）、`get_zenith`（平面オブジェクトは z 方向の厚みがないため中心に落ちる）、`get_z_index_reference_point`（ソート基準点、これも中心）。コンソールには4つの低レベル統計が出力される：右端/左端の x、x に対して max で削減した値、`points` 配列のファミリー連結形状 (32, 3)、輪郭サンプル点の形状 (16, 3)。

<video src="../../en_US/02-Mobjects/assets/RTM output/03-Measurement-stats.mp4" controls width="560"></video>

> 注意:
>
> - `get_center_of_mass` は**頂点平均**、`get_midpoint` は**パス中点**。円では一方は中心、他方は円周上にあるため、混同しないこと。
> - `get_zenith` / `get_nadir` は3Dオブジェクトでのみ意味を持つ。
> - `get_extremum_along_dim` / `reduce_across_dimension` は `get_top` などのメソッドの裏側。空のオブジェクトでは 0 ではなく `None` を返すため、算術に使う前に空でないことを確認すること。

---

関連: [配置](02-Positioning.md) · [アップデータ](08-Updaters.md)