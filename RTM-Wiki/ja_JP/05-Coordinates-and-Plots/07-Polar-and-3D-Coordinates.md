# 極座標と3D座標

このセクションでは、非デカルト座標と3Dを扱います。

- `PolarPlane`、極座標平面（`plot_polar_graph` は `r=f(θ)` の線を描画します）
- `ThreeDAxes`、3D座標系（`c2p(x,y,z)` 変換、`move_camera` で視点を回転）
- `Axes.plot_surface`、パラメトリック曲面

3つのサンプルはすべて実際にレンダリングされます（`surface` は最後のセクションで扱います）。

> 注意: 3Dシーンでは必ず `ThreeDScene` を使い、`move_camera` の前に `self.play = win.play` を接続する必要があります。`move_camera` は内部で `self.play` を呼び出すため、接続しないとエラーになるか画面が止まります。

## PolarPlane

```python
def __init__(
    self,
    radius_max: float = 4.0,
    size: float | None = None,
    radius_step: float = 1,
    azimuth_step: int | None = None,
    azimuth_units: str = "PI radians",
    azimuth_compact_fraction: bool = True,
    azimuth_offset: float = 0,
    azimuth_direction: str = "CCW",
    azimuth_label_buff: float = 0.1,
    azimuth_label_font_size: int = 24,
    radius_config: dict[str, Any] | None = None,
    background_line_style: dict[str, Any] | None = None,
    faded_line_style: dict[str, Any] | None = None,
    faded_line_ratio: int = 1,
    make_smooth_after_applying_functions: bool = True,
    **kwargs: Any,
):
```

極座標平面: 同心円 = 半径目盛り、放射状の線 = 角度目盛りです。`add_coordinates()`（半径の数値と角度ラベル）に対応しています。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `radius_max` | `float` | `4.0` | 最大半径 |
| `size` | `float \| None` | `None` | 平面の直径（指定すると、半径からの自動スケーリングを上書きします） |
| `radius_step` | `float` | `1` | 同心円の間隔 |
| `azimuth_units` | `str` | `"PI radians"` | 角度ラベルの単位: `"PI radians"`/`"radians"`/`"degrees"` |
| `azimuth_step` | `int \| None` | `None` | 放射状の線の間隔（π分数の個数） |
| `azimuth_direction` | `str` | `"CCW"` | 正の角度の向き（`CCW`/`CW`） |
| `azimuth_label_font_size` | `int` | `24` | 角度ラベルのフォントサイズ |
| `background_line_style` | `dict \| None` | `None` | 同心円と放射状の線のスタイル（`stroke_color`/`stroke_width`…） |
| `faded_line_ratio` | `int` | `1` | 薄い補助線の密度（`0` でオフ） |

#### サンプル: `plot_polar_graph` で五弁のバラを描く

`PolarPlane(size=6)` は角度をπ分数でラベル付けし、`add_coordinates()` が目盛りの数値を追加します。`plot_polar_graph(lambda th: 2*sin(5θ))` が五弁のバラを描きます。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PolarDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #"self" という名前のmanimウィンドウを "win" という名前のRTMウィンドウにバインド
        title = Text("07-PolarPlane", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=0.5)   #タイトルを書き出す

        plane = PolarPlane(size=5,   #引数 "size": 平面の直径
                           azimuth_units="PI radians",   #引数 "azimuth_units": 方位角をπ分数でラベル付け
                           background_line_style={"stroke_color": TEAL, "stroke_width": 2},   #同心円と放射状の線のスタイル
                           ).add_coordinates()   #"add_coordinates": 半径の数値 + 角度ラベル
        rose = plane.plot_polar_graph(lambda th: 2 * np.sin(th * 5),   #"plot_polar_graph": r=f(θ) の極座標曲線を描画
                                      theta_range=[0, TAU], color=ORANGE)   #五弁のバラ
        lab = Text("plot_polar_graph(2*sin(5*theta))",
                   font_size=18, color=GREY_B).to_edge(DOWN, buff=0.3)   #メソッド名のキャプションラベル
        win.play(Create(plane), FadeIn(lab), run_time=1.0)   #極座標平面（ラベル付き）とキャプションが同時に表示される
        win.play(Create(rose), run_time=1.2)   #バラ曲線を描画
        win.play(Wait(0.6))   #0.6秒待機
        win.close()   #RTMウィンドウを閉じる


# ===== サンプル2: ThreeDAxes 3D座標系 ==========================
```

このコードの動作:

- `PolarPlane` の同心円と放射状の線は、`background_line_style` によって均一にスタイル設定されたグリッドです。
- `plot_polar_graph` はスカラー関数 `r(θ)`（`(x,y)` ベクトルではありません）を受け取り、`theta_range=[0, TAU]` にわたってサンプリングし、接続用にデカルト座標の点へ変換します。`2*sin(5θ)` は古典的な五弁のバラです。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-polar.mp4" controls width="560"></video>

> 注意:
>
> - `plot_polar_graph` に渡す関数が返すのは**半径**（スカラー）であり、座標ではありません。
> - RTM と CE では、`Create(PolarPlane)` の中間フレームの描画順がわずかに異なります（最終的な画像は同一です）。フレーム単位で比較する場合は最終フレームで一致とみなしてください。

## ThreeDAxes

```python
def __init__(
    self,
    x_range: Sequence[float] | None = (-6, 6, 1),
    y_range: Sequence[float] | None = (-5, 5, 1),
    z_range: Sequence[float] | None = (-4, 4, 1),
    x_length: float | None = 10.5,
    y_length: float | None = 10.5,
    z_length: float | None = 6.5,
    z_axis_config: dict[str, Any] | None = None,
    z_normal: Vector3DLike = array([0.0, -1.0, 0.0]),
    num_axis_pieces: int = 20,
    light_source: Point3DLike = array([-7.0, -9.0, 10.0]),
    depth: Any = None,
    gloss: float = 0.5,
    **kwargs,
):
```

3D座標系（`Axes` の3D版）: x/y/z 軸と `c2p(x, y, z)` による3D変換を備え、`add_coordinates(x, y, z)` で軸ごとに目盛りを追加できます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `x_range` / `y_range` / `z_range` | `Sequence[float] \| None` | `(-6,6,1)`/`(-5,5,1)`/`(-4,4,1)` | 各軸のデータ範囲と目盛り間隔 |
| `x_length` / `y_length` / `z_length` | `float \| None` | `10.5`/`10.5`/`6.5` | 各軸の画面上の長さ |
| `z_axis_config` | `dict \| None` | `None` | z軸のスタイル |
| `z_normal` | `Vector3DLike` | `[0,-1,0]` | z軸の向き |
| `gloss` | `float` | `0.5` | **上流のパラメータ。RTMのVulkanレンダリング経路では読み取られません（視覚効果なし）** — manim自身のOpenGLシェーダー（`manim/renderer/shaders/**/*.glsl`）にのみ現れます。RTMはその経路を通らないため、この値を変更しても効果はありません |

#### サンプル: `ThreeDAxes` + `move_camera` で奥行きを確認する

`ThreeDAxes` に目盛りを設定した後、空間上の2点 `c2p(1,1,2)` / `c2p(-2,2,-3)` を配置します。`move_camera(theta=-0.6, phi=1.1)` で3Dビューに回転すると、2点の奥行きの差がすぐに見えます。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ThreeDAxesDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #"self" という名前のmanimウィンドウを "win" という名前のRTMウィンドウにバインド
        self.play = win.play   #move_cameraは内部でself.playを呼び出すため、先に接続する
        title = Text("07-ThreeDAxes", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=0.5)   #タイトルを書き出す

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-4, 4, 1),   #3つの軸のデータ範囲
                        x_length=7, y_length=7, z_length=5)   #各軸の画面上の長さ
        ax.add_coordinates(range(-2, 3), None, range(-4, 5, 2))   #"add_coordinates": x/zに目盛りを指定、yは既定
        d1 = Dot(ax.c2p(1, 1, 2), color=RED)   #"c2p": 3Dデータ座標 -> シーン上の点
        d2 = Dot(ax.c2p(-2, 2, -3), color=GREEN)
        lab = Text("ThreeDAxes + c2p(1,1,2) / c2p(-2,2,-3)",
                   font_size=24, color=GREY_B).to_edge(DOWN)   #メソッド名のキャプションラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.8)   #3D座標軸とキャプションが同時に表示される
        win.play(FadeIn(d1), FadeIn(d2), run_time=0.4)   #2つの空間上の点がフェードイン
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.0)   #"move_camera": 3Dビューに回転して奥行きを示す
        win.play(Wait(0.6))   #0.6秒待機
        win.close()   #RTMウィンドウを閉じる


# ===== サンプル3: Axes.plot_surface パラメトリック曲面 =====================
```

このコードの動作:

- `self.play = win.play` は manim の `self.play` を RTM ウィンドウに接続します（`move_camera` は内部でこれを呼び出します）。
- `c2p(1,1,2)` は3Dデータ座標をシーン上の点に変換し、そのまま `Dot` に渡します。
- `move_camera(theta=-0.6, phi=1.1)` はカメラを回転させます。初期ビューでは赤と緑の点が重なって奥行きが隠れていますが、回転後は z 方向の距離がすぐに開けます。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-threed.mp4" controls width="560"></video>

> 注意:
>
> - `move_camera` を有効にするには、**順序**として先に `win.scene = self`、次に `self.play = win.play` とします。
> - `add_coordinates` の3つの引数は x/y/z 軸に対応します（`None` = 既定の目盛り）。

## plot_surface

`Axes.plot_surface(function, u_range, v_range, resolution)` は `f(u, v)` をパラメトリック曲面（`resolution=(u分割数, v分割数)`）にサンプリングし、`Surface` を返します。通常の mobject と同様に `FadeIn` / `Create` / 変形が可能です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `function` | `Callable[[float, float], float]` | 必須 | パラメトリック高さ関数 `f(u, v)` |
| `u_range` / `v_range` | `Sequence[float]` | `(0,1)` | 2つのパラメータ区間 |
| `resolution` | `Sequence[int]` | `(32,32)` | u/v 方向に何分割するか（分割が少ないほど面が粗くなります） |

#### サンプル: `plot_surface(sin(u)·cos(v))` で曲面の起伏を確認する

同じ `ThreeDAxes` 上に `sin(u)*cos(v)` を描きます。`resolution=(12, 12)` で面がはっきり見えるままになります。最後に `move_camera` で3Dビューに回転して起伏を示します。

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, ThreeDScene, ThreeDAxes, PolarPlane, Dot, Text, np,
    YELLOW, TEAL, BLUE, ORANGE, RED, GREEN, GREY_B, UP, DOWN, UR, TAU,
    Create, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SurfaceDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   #"self" という名前のmanimウィンドウを "win" という名前のRTMウィンドウにバインド
        self.play = win.play   #move_cameraは内部でself.playを呼び出すため、先に接続する
        title = Text("07-plot_surface", font_size=34, color=YELLOW).to_edge(UP)   #ページタイトル
        win.play(Write(title), run_time=0.5)   #タイトルを書き出す

        ax = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 2, 1))   #3つの軸のデータ範囲
        surf = ax.plot_surface(lambda u, v: np.sin(u) * np.cos(v),   #"plot_surface": パラメトリック曲面
                               u_range=(-3, 3), v_range=(-3, 3), resolution=(12, 12))   #u/v範囲とグリッド解像度
        lab = Text("plot_surface(sin(u)*cos(v))",
                   font_size=24, color=GREY_B).to_edge(DOWN)   #メソッド名のキャプションラベル
        win.play(Create(ax), FadeIn(lab), run_time=0.6)   #座標軸とキャプションが同時に表示される
        win.play(FadeIn(surf), run_time=0.6)   #曲面がフェードイン
        self.move_camera(theta=-0.6, phi=1.1, run_time=1.0)   #3Dビューに回転して曲面の起伏を示す
        win.play(Wait(0.6))   #0.6秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: `plot_surface` はまず `u_range × v_range` を `resolution` に従ってパラメトリックグリッドに分割します。各グリッドセルについて、4つの角 `c2p(u, v, f(u,v))` を取り、それらを1つの面に結合してレンダラーに渡します。

`resolution=(12, 12)` では合計144面になります。`FadeIn` 後、各面は自身の法線でシェーディングされるため、ビューを回転させると `sin(u)·cos(v)` の山と谷が見えます。これは**パラメトリック曲面**であり、`u` / `v` は `c2p` を通らず、`plot_surface` 自身の高さ関数に直接渡されます。

<video src="../../en_US/05-Coordinates-and-Plots/assets/RTM output/07-Polar-and-3D-Coordinates-surface.mp4" controls width="560"></video>

> 注意:
>
> - `plot_surface` は**パラメトリック曲面**（`(u,v) → f(u,v)`）であり、`plot`（`x → f(x)`）と同じものではありません。
> - `resolution` が数えるのは**分割数**であり、点数ではありません。`(12, 12)` では 12×12 = 144 面になります。分割が少なすぎると曲面が多角形に見えます。
>
> このページのRTM版はManimCE版とフレーム単位で一致しています（198フレーム / 3.30秒、`frames>4.0: 0`、`tests/test_plot_surface.py` でカバー）。

---

関連: [2次元座標系](02-Axes.md) · [グリッドと複素平面](04-Grids-and-Complex-Plane.md) · [関数曲線のプロット](05-Function-Graphs.md)