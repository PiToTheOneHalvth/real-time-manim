# 基本3Dオブジェクト (2): 線分、矢印、回転体

前のページから続き、このページでは太い3D線分 `Line3D`、3D矢印 `Arrow3D`、および掃引曲面から構築される2つの回転体 `Cone` / `Cylinder` を扱います。

## Line3D

```python
Line3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, color: ParsableManimColor | None = None, resolution: int | tuple[int, int] = 24, **kwargs)
```

厚みのある円柱で、3D空間での「線」として使われます。`Arrow3D` はそのサブクラスです。クラスメソッド `Line3D.parallel_to(line, point=ORIGIN, length=5)` / `Line3D.perpendicular_to(line, point=ORIGIN, length=5)` は平行/垂直な線分を構築します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `start` | `Point3DLike` または `Mobject` | `LEFT` | 始点。`[x, y, z]` または別の mobject を**受け入れます**（中心が自動的に取得されます） |
| `end` | `Point3DLike` または `Mobject` | `RIGHT` | 終点 |
| `thickness` | `float` | `0.02` | 円柱の半径（線の太さ）。任意の正の数を**受け入れます**。サンプルでは見やすくするため `0.06` を使用しています |
| `color` | `ParsableManimColor \| None` | `None` | 色。`None` はデフォルトの白を維持します |
| `resolution` | `int \| tuple[int,int]` | `24` | int はサンプル点数。`(u, v)` を渡すとチェッカーボードの数も制御します |
| `**kwargs` | `Any` | — | `Cylinder` (`stroke_width`、`fill_opacity`、…) に転送されます |

#### サンプル: `Line3D` のバリエーション

`Create` で少しずつ描かれる太い黄色の主線分と、`parallel_to` / `perpendicular_to` クラスメソッドで構築された2本の参照線分を配置し、90°回転させて空間的な関係を示します。

```python
from real_time_manim import ThreeDScene, Line3D, Text, \
    GREY_B, YELLOW, UP, DOWN, DEGREES, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class Line3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        self.play = win.play   # move_camera は内部的に self.play を呼び出すため、最初にウィンドウへ配線する（このサンプルの Create は win.play を通るので配線不要）
        title = Text("01b-line3d", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        line = Line3D(start=[-2, -1, 0], end=[2, 1, 1.5], thickness=0.06, color=YELLOW)   # 太い黄色の主線分
        para = Line3D.parallel_to(line, point=[-1, -2.5, 0], length=4)   # 指定点を通り、主線分に平行な線分
        perp = Line3D.perpendicular_to(line, point=[2, -2, 0.75], length=3)   # 指定点を通り、主線分に垂直な線分
        self.add(para, perp)   # 最初に2本の参照線分をシーンに追加
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 斜めの視点を設定
        win.play(Create(line), run_time=0.8)   # 主線分を少しずつ描画
        win.play(Wait(0.5))   # 0.5秒停止して平行/垂直関係を確認
        self.move_camera(theta=-135 * DEGREES, run_time=1.2)   # 90°の軌道回転をアニメーション
        win.play(Wait(0.4))   # 0.4秒停止して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まず2本の参照線分を配置します。

- 1本は `Line3D.parallel_to(主線分, point=..., length=4)` で構築され、指定点を通り主線分に平行です。
- もう1本は `perpendicular_to` で構築され、主線分に垂直です。

その後、`Create` が黄色の主線分を始点から終点まで少しずつ描画します。0.5秒の停止後、90°回転し、3本の線分の平行/垂直関係が3D空間で成立していることを側面から確認します。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-line3d.mp4" controls width="560"></video>

> 注意:
>
> - `Create` は RTM で動作します（`Line3D` は少しずつの描画をサポート）。
> - **2026-10-17 にテスト済み**: このサンプルで実際に `self.play = win.play` の配線が必要なのは `move_camera` だけです（`move_camera` は内部的に `self.play` を呼び出すため、配線がないと軌道回転が動きません）。`Create` は `Scene.play` を迂回して `win.play(Create(...))` として直接再生されるため、配線なしでも描画されます。
> - デフォルトの `thickness=0.02` は非常に細いため、クリップでは見えるように 0.06 に拡大しています。

## Arrow3D

```python
Arrow3D(start: Point3DLike = LEFT, end: Point3DLike = RIGHT, thickness: float = 0.02, height: float = 0.3, base_radius: float = 0.08, color: ParsableManimColor = WHITE, resolution: int | tuple[int, int] = 24, **kwargs)
```

円柱状のシャフトと円錐状の先端（`Line3D` のサブクラス）でできた3D矢印で、軸ベクトル、力/速度の方向を示すために使われます。`get_end()` は先端座標を返します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `start` | `Point3DLike` | `LEFT` | 始点 |
| `end` | `Point3DLike` | `RIGHT` | 終点（矢印の先端位置） |
| `thickness` | `float` | `0.02` | シャフトの半径 |
| `height` | `float` | `0.3` | 円錐の高さ。任意の正の数を**受け入れます** |
| `base_radius` | `float` | `0.08` | 円錐の底面半径 |
| `color` | `ParsableManimColor` | `WHITE` | 矢印全体の色 |
| `resolution` | `int \| tuple[int,int]` | `24` | シャフトのサンプル数 |
| `**kwargs` | `Any` | — | `Line3D`/`Cone` に転送されます |

#### サンプル: `Arrow3D` のバリエーション

デフォルトの白い矢印と、赤い「大きな円錐」矢印（`height=0.6`、`base_radius=0.18`）を対比し、`get_end()` で読み出した先端座標から作成した追従ラベルを付けます。

```python
from real_time_manim import ThreeDScene, Arrow3D, Text, \
    GREY_B, RED, YELLOW, UP, UR, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class Arrow3DDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        self.play = win.play   # move_camera は内部的に self.play を呼び出すため、最初にウィンドウへ配線する
        title = Text("01b-arrow3d", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        a = Arrow3D(start=[-2, -1, 0], end=[1.5, 0.5, 1.5])   # デフォルトの白い3D矢印
        b = Arrow3D(start=[0, -2.5, 0], end=[-1.5, -2.5, 2], color=RED,   # 赤い矢印: 大きめの円錐
                    thickness=0.08, height=0.6, base_radius=0.18)
        tip = Text("tip=(%.1f, %.1f, %.1f)" % tuple(a.get_end()),   # 矢印先端座標をラベルに整形
                   font_size=24, color=GREY_B).next_to(a.get_end(), UR, buff=0.2)   # 矢印の先端の隣に配置
        self.add_fixed_orientation_mobjects(tip)   # 向きのみ固定: テキストはカメラを向くが3D空間に留まる
        self.add(a, b, tip)   # 2本の矢印とラベルをシーンに追加
        print("arrow tip:", a.get_end())   # コンソールにもコピーを出力
        self.set_camera_orientation(phi=65 * DEGREES, theta=-60 * DEGREES)   # 斜めの視点を設定
        win.play(Wait(0.8))   # 0.8秒停止して2本の矢印を確認
        self.move_camera(theta=-150 * DEGREES, run_time=1.2)   # 90°の軌道回転をアニメーション
        win.play(Wait(0.4))   # 0.4秒停止して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 2本の3D矢印を配置します。

- 白い矢印はすべてデフォルトを使用します。
- 赤い矢印はシャフトを太くし（`thickness=0.08`）、円錐を大きくして（`height=0.6`、`base_radius=0.18`）、円錐が単独で調整可能であることを一目で示します。

次に、`a.get_end()` が白い矢印の先端座標を読み出し、それを先端の隣に固定されたテキストラベルに整形します（`add_fixed_orientation_mobjects` は向きのみをロックするため、テキストは常にカメラを向きます）。90°回転すると、ラベルはフレーム内で先端を追従します。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-arrow3d.mp4" controls width="560"></video>

> 注意: `end` は**矢印の先端**の位置であり、シャフトの端ではありません。そのため、円錐は `end` を少し越えて突き出ます（円錐の高さ `height` の分）。「A から B へ」向けるには、B の座標をそのまま `end` として渡します。

## Cone

```python
Cone(base_radius: float = 1, height: float = 1, direction: Vector3DLike = Z_AXIS, show_base: bool = False, v_range: tuple[float, float] = (0, TAU), u_min: float = 0, checkerboard_colors: Iterable[ParsableManimColor] | Literal[False] = False, **kwargs)
```

底面半径と高さで定義される円錐（`Surface` のサブクラス）で、頂点は `direction` に沿います。`set_direction()` で向きを変更し、`get_start()/get_end()` は底面中心/頂点を返します。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `base_radius` | `float` | `1` | 底面半径。任意の正の数を**受け入れます** |
| `height` | `float` | `1` | 底面から頂点までの高さ |
| `direction` | `Vector3DLike` | `Z_AXIS` | 頂点の方向（円錐はその方向に回転されます） |
| `show_base` | `bool` | `False` | 底面の円盤を描画するかどうか。`True` / `False` を**受け入れます** |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | 方位角の範囲。扇形の円錐を切り取れます（例: 半周なら `(0, PI)`） |
| `u_min` | `float` | `0` | 頂点での半径（>0 で「切り取られた」円錐台になります） |
| `checkerboard_colors` | `Iterable[...] \| False` | `False` | チェッカーボード色。`False` は単色を意味します |
| `**kwargs` | `Any` | — | `Surface`（`fill_color`、`resolution`、…）に転送されます |

#### サンプル: `Cone` のバリエーション

左側には底面円盤付きの標準的な円錐（`show_base=True`）、右側には `u_min=0.5`（頂点を切り取り）と `v_range=(0, PI)`（半周のみ）で切り取られた扇形の円錐を配置します。

```python
from real_time_manim import ThreeDScene, Cone, Text, \
    GREEN, GREY_B, YELLOW, PI, UP, DOWN, LEFT, RIGHT, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class ConeDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        self.play = win.play   # move_camera は内部的に self.play を呼び出すため、最初にウィンドウへ配線する
        title = Text("01b-cone", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        a = Cone(base_radius=1, height=2, show_base=True)   # 底面円盤付きの標準的な円錐
        a.shift(LEFT * 2.5)   # 左側に配置
        b = Cone(base_radius=1, height=2, u_min=0.5, v_range=(0, PI))   # 頂点を切り取り + 半周のみ
        b.set_color(GREEN)   # 色変更: Surface サブクラスの "color=" パラメータは効果がありません。構築後に set_color を呼び出します
        b.shift(RIGHT * 2.5)   # 右側に配置
        tag1 = Text("show_base=True", font_size=24, color=GREY_B).next_to(a, DOWN)   # 左下のラベル
        tag2 = Text("u_min=0.5 v_range=(0,PI)", font_size=24, color=GREY_B).next_to(b, DOWN)   # 右下のラベル
        self.add(a, b, tag1, tag2)   # 2つの円錐とラベルをシーンに追加
        self.set_camera_orientation(phi=65 * DEGREES, theta=-30 * DEGREES)   # 斜めの視点を設定
        win.play(Wait(0.8))   # 0.8秒停止して形状の違いを確認
        self.move_camera(theta=-120 * DEGREES, run_time=1.2)   # 90°の軌道回転をアニメーション
        win.play(Wait(0.4))   # 0.4秒停止して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 左側には `show_base=True` の標準的な円錐を配置し、底面が円盤で閉じられています。右側は同時に3つの点を変更します：

- `u_min=0.5` は頂点を平らにして円錐台にします。
- `v_range=(0, PI)` は方位角を半周のみ生成し、「切り開かれた半円錐」になります。
- そして `.set_color(GREEN)` で緑色に再着色します（`color=` パラメータは効果がありません。下記の注を参照）。

90°横に回転すると、切り取られた断面と平らな上面が現れます。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cone.mp4" controls width="560"></video>

> 注意:
>
> - `u_min > 0` は円錐の頂点を切り取って円錐台にし、上部に半径 `u_min` の円形の穴を残します。
> - `v_range` を切り詰めると円錐は「開いた」状態になり、内部がまっすぐ見えます。
> - `direction` のデフォルトは `Z_AXIS`（頂点が上）です。`RIGHT` を渡すと横向きになります。
> - 再着色には **`Cone(..., color=GREEN)` と書かないでください**。`Surface` サブクラスは構築中に面が生成される前に `color=` を飲み込むため、色は効果を持ちません（上流の挙動で、両エンジンで同じ）。正しい形は構築後に `.set_color(...)` を呼び出すこと（サンプルの通り）か、または `checkerboard_colors=False, fill_color=...` を渡すことです。

## Cylinder

```python
Cylinder(radius: float = 1, height: float = 2, direction: Vector3DLike = Z_AXIS, v_range: tuple[float, float] = (0, TAU), show_ends: bool = True, resolution: int | tuple[int, int] = (24, 24), **kwargs)
```

`direction` を中心軸とする円柱（`Surface` のサブクラス）で、デフォルトで上面と下面のキャップがあります。`Line3D` の基底クラスです。`set_direction()` と `add_bases()` がよく使われます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `radius` | `float` | `1` | 半径 |
| `height` | `float` | `2` | 中心軸に沿った高さ |
| `direction` | `Vector3DLike` | `Z_AXIS` | 中心軸の方向。`Z_AXIS`、`RIGHT` などの方向ベクトルを**受け入れます** |
| `v_range` | `tuple[float,float]` | `(0, TAU)` | 方位角の範囲。半円柱も可能です（例: `(0, PI)`） |
| `show_ends` | `bool` | `True` | 上面/下面のキャップを描画するかどうか。`True` / `False` を**受け入れます** |
| `resolution` | `int \| tuple[int,int]` | `(24, 24)` | サンプル解像度 |
| `**kwargs` | `Any` | — | `Surface` に転送されます |

#### サンプル: `Cylinder` のバリエーション

左側にはデフォルトの円柱（上面と下面のキャップ付き）、右側には `show_ends=False` + `v_range=(0, PI)` の半周分の壁 + `direction=RIGHT` で水平に寝かせたものを配置します。

```python
from real_time_manim import ThreeDScene, Cylinder, Text, \
    GREY_B, RED, YELLOW, PI, UP, DOWN, LEFT, RIGHT, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class CylinderDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        self.play = win.play   # move_camera は内部的に self.play を呼び出すため、最初にウィンドウへ配線する
        title = Text("01b-cylinder", font_size=34, color=YELLOW).to_edge(UP)   # サンプルタイトル
        self.add_fixed_in_frame_mobjects(title)   # タイトルを画面に固定
        a = Cylinder(radius=0.8, height=2.5)   # 上面と下面のキャップ付きのデフォルト円柱
        a.shift(LEFT * 2.5)   # 左側に配置
        b = Cylinder(radius=0.8, height=2.5, show_ends=False, v_range=(0, PI),   # キャップなし + 壁の半周
                     direction=RIGHT)   # 中心軸を水平にする
        b.set_color(RED)   # 色変更: Surface サブクラスの "color=" パラメータは効果がありません。構築後に set_color を呼び出します
        b.shift(RIGHT * 2.5 + UP * 0.4)   # 右側に少し高く配置
        tag1 = Text("show_ends=True", font_size=24, color=GREY_B).next_to(a, DOWN)   # 左下のラベル
        tag2 = Text("half + no ends + direction", font_size=24, color=GREY_B).next_to(b, DOWN)   # 右下のラベル
        self.add(a, b, tag1, tag2)   # 2つの円柱とラベルをシーンに追加
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)   # 斜めの視点を設定
        win.play(Wait(0.8))   # 0.8秒停止して形状の違いを確認
        self.move_camera(theta=-135 * DEGREES, run_time=1.2)   # 90°の軌道回転をアニメーション
        win.play(Wait(0.4))   # 0.4秒停止して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 左側はデフォルトの円柱（`show_ends=True`、上面と下面がキャップされた中実の筒）です。右側は3つの点を変更します：

- `show_ends=False` はキャップを除去します。
- `v_range=(0, PI)` は壁を半周分のみ保持し、トラフ形の半円柱になります。
- `direction=RIGHT` は中心軸を垂直から水平に寝かせます。

最後に `.set_color(RED)` で赤色に再着色します。90°回転すると、開いた側から壁の内側が見えます。

<video src="../../en_US/06-Three-Dimensional/assets/RTM output/01b-Basic-3D-Objects-Advanced-cylinder.mp4" controls width="560"></video>

> 注意:
>
> - `direction` は**中心軸の方向**を変更します。`RIGHT` を渡した後は `height` は x 軸に沿って測定されるため、垂直方向の高さとして扱い続けないでください。
> - `Cylinder` は `Line3D` の基底クラスなので、`Line3D` のすべてのパラメータ（`thickness` は実際には `radius`）はここから継承されます。
> - 再着色は `Cone` と同じです。`color=` パラメータは効果がありません（チェッカーボードの面によって上書きされます、上流の挙動）。構築後に `.set_color(...)` を呼び出してください。

---

関連: [基本3Dオブジェクト (1)](01-Basic-3D-Objects.md) · [曲面](02-Surfaces.md)