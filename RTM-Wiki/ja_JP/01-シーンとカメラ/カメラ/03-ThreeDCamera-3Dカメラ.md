# ThreeDCamera (3Dカメラ)

3Dカメラ: ビューは5つの `ValueTracker`(`phi` / `theta` / `focal_distance` / `gamma` / `zoom`)に保存され、全体を `set`/`get` したり、トラッカーを直接アニメーションしたりできます。照明、シェーディング、投影モードもこのカメラの責務です。

ビューは通常、`ThreeDScene` の `set_camera_orientation` / `move_camera` で設定します( [ThreeDScene](../特殊シーン/02-ThreeDScene-3Dシーン.md) 参照)。このページでは、カメラ**自身**のコンストラクタ引数とメソッドについて説明します。

## 引数

### class ThreeDCamera (コンストラクタ引数)

```python
def __init__(self, focal_distance: float = 20.0, shading_factor: float = 0.2, default_distance: float = 5.0, light_source_start_point: Point3DLike = 9 * DOWN + 7 * LEFT + 10 * OUT, should_apply_shading: bool = True, exponential_projection: bool = False, phi: float = 0, theta: float = -90 * DEGREES, gamma: float = 0, zoom: float = 1, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `focal_distance` | `float` | `20.0` | 焦点距離。**任意の正の数を受け付け**、大きいほど遠近感が平坦になります。実行時には `set_focal_distance` を使用します |
| `shading_factor` | `float` | `0.2` | 明暗シェーディングの強さ。**渡さないでください**: 0.21では保存されますが未使用です(コードベースのどこにも読み取られる箇所がありません)。そのため値を変えても画像は変わりません |
| `default_distance` | `float` | `5.0` | 既定の距離。**渡さないでください**: 上記と同様、保存されますが未使用です |
| `light_source_start_point` | `Point3DLike` | `9*DOWN + 7*LEFT + 10*OUT` | 光源の位置。**任意の座標を受け付け**ます。反対側に動かすと立方体の明暗面が反転します(サンプルセグメント2) |
| `should_apply_shading` | `bool` | `True` | 3Dオブジェクトをシェーディングするかどうか。**`True`/`False` を受け付け**、実行時に属性を変更しても機能します(サンプルセグメント3) |
| `exponential_projection` | `bool` | `False` | 指数投影を使って遠距離の歪みを軽減するか。**`True`/`False` を受け付け**ます(サンプルはプロジェクト節を参照) |
| `phi` | `float` | `0` | 初期極角(Z軸との角度、ラジアン)。**ラジアンを受け付け**ます(コンストラクタで渡された通りに有効、サンプルセグメント1) |
| `theta` | `float` | `-90 * DEGREES` | 初期方位角(Z軸周り、ラジアン)。上記と同様 |
| `gamma` | `float` | `0` | 初期ロール角(ラジアン)。上記と同様 |
| `zoom` | `float` | `1` | 初期ズーム倍率。上記と同様 |
| `**kwargs` | `Any` | — | `Camera.__init__` へ転送されます( [Camera](01-Camera-Cairo-ベースカメラ.md) 参照) |

**戻り値**: なし(インスタンスを構築します)。

コンストラクタ引数を渡す方法: `Scene` の `camera_class` は**クラスのみ**を受け取り、レンダラーは引数なしの `camera_class()` 呼び出しでカメラを構築します。コンストラクタ引数を渡すには、`functools.partial(ThreeDCamera, ...)` または既定値を上書きするサブクラスを使う必要があります(サンプルでは `partial` を使用)。

また、`ThreeDScene` のコンストラクタにある「既定の角度付きカメラ向き」引数(`default_angled_camera_orientation_kwargs`)は**保存されますが未使用**です(両エンジンとも正面ビューをレンダリングします、 [ThreeDScene](../特殊シーン/02-ThreeDScene-3Dシーン.md) ページ参照)。これを `ThreeDCamera` 自身の `phi`/`theta` と混同しないでください。

#### サンプル: class ThreeDCamera (コンストラクタ引数)

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorAngleDemo(ThreeDScene):
    def __init__(self, **kwargs):
        # "camera_class"はクラスのみを受け取ります(レンダラーは引数なしで呼び出してカメラを構築します)。
        # コンストラクタ引数はfunctools.partialで包んで渡す必要があります
        super().__init__(camera_class=partial(ThreeDCamera, phi=70 * DEGREES, theta=-60 * DEGREES), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # シーンメソッドは内部的にself.playを呼ぶので、先にウィンドウへ接続します
        axes = ThreeDAxes()   # 既定の3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("ctor phi=70 theta=-60 (no set_camera_orientation)", font_size=26, color=YELLOW)   # 上部のキャプション
        self.camera.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定してカメラと一緒に回転しないようにします
        cap.to_edge(UP)   # タイトルを画面の上端へ移動
        self.add(axes, cube, cap)   # 軸、立方体、タイトルをシーンに追加
        win.play(FadeIn(cube), run_time=0.5)   # 立方体がフェードイン: ビューは既に角度付きです
        win.play(Wait(1.2))   # 1.2秒ホールド: コンストラクタ引数による初期ビューが直接反映されます
        win.close()   # RTMウィンドウを閉じる


class CtorLightDemo(ThreeDScene):
    def __init__(self, **kwargs):
        # さらに"light_source_start_point"もpartialでコンストラクタへ渡します: 光源が右上前方へ反転します
        super().__init__(camera_class=partial(
            ThreeDCamera, light_source_start_point=9 * UP + 7 * RIGHT + 10 * OUT), **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # シーンメソッドは内部的にself.playを呼ぶので、先にウィンドウへ接続します
        axes = ThreeDAxes()   # 既定の3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("ctor light=9U+7R+10O", font_size=30, color=YELLOW)   # 上部のキャプション
        self.camera.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルを画面の上端へ移動
        self.add(axes, cube, cap)   # 軸、立方体、タイトルをシーンに追加
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   # 前のセグメントと同じ角度に戻し、照明のみを比較
        win.play(FadeIn(cube), run_time=0.5)   # 立方体がフェードイン: 明暗面が前のセグメントと反対になります
        win.play(Wait(1.0))   # 1.0秒ホールド
        win.close()   # RTMウィンドウを閉じる


class CtorShadingDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # シーンメソッドは内部的にself.playを呼ぶので、先にウィンドウへ接続します
        axes = ThreeDAxes()   # 既定の3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("should_apply_shading=True", font_size=30, color=YELLOW)   # 上部のキャプション
        self.camera.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルを画面の上端へ移動
        self.add(axes, cube, cap)   # 軸、立方体、タイトルをシーンに追加
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   # ビューを明示的に設定
        win.play(FadeIn(cube), run_time=0.5)   # 立方体がフェードイン: 面ごとに明るさが異なります
        win.play(Wait(0.7))   # 0.7秒ホールド
        self.camera.should_apply_shading = False   # シェーディングをオフ: 全面が同じ色になります
        cap.become(Text("should_apply_shading=False", font_size=30, color=YELLOW).to_edge(UP))   # キャプションを入れ替え
        win.play(Wait(1.0))   # 1.0秒ホールドしてフラットな色を確認
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 対照的な3つのセグメント。

- セグメント1は、コンストラクタ引数 `partial(ThreeDCamera, phi=70°, theta=-60°)` のみを使って角度付きビューを設定します。`set_camera_orientation` 呼び出しが**一切ない**のに最初から画像が角度付きになり、`ThreeDCamera` のビュー用コンストラクタ引数が本当に機能することを示します。
- セグメント2は、光源を既定の「左下後方」から「右上前方」(`9*UP + 7*RIGHT + 10*OUT`)へ反転し、明示的な呼び出しでビューを同じ角度に戻して照明のみを比較します。立方体の明暗面が完全に反転します。
- セグメント3は `should_apply_shading` を示します。前半は面ごとに明るさが異なり(シェーディングあり)、途中でオフにすると全面が同じ青(フラットカラー)になります。

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-ctor.mp4" controls width="560"></video>

> 注意:
>
> - フレーム抽出で確認済みの結論: `ThreeDCamera` 自身の `phi`/`theta`/`gamma`/`zoom` コンストラクタ引数はRTMとManimCEの**両方で有効**です(セグメント1)。実際に「保存されるが未使用」なのは `ThreeDScene` 側の `default_angled_camera_orientation_kwargs`/`ambient_camera_rotation` です。
> - それでも日常的には、`construct` 内で明示的に `self.set_camera_orientation(...)` を呼ぶのが最善です。コンストラクタチェーンに依存せず、最も直接的で変更も容易です。
> - `shading_factor`/`default_distance` は0.21ではデッドパラメータなので、調整に手間をかける必要はありません。
> - `MLWindow(w, h)` は要求したサイズのまま出力されます。合法でも未テストの組み合わせでは1行のヒントが表示されます。

### ThreeDCamera ビューパラメータ (get_* / set_* / get_value_trackers)

```python
def get_phi(self) -> float:
def get_theta(self) -> float:
def get_gamma(self) -> float:
def get_zoom(self) -> float:
def get_focal_distance(self) -> float:
def set_phi(self, value: float) -> None:
def set_theta(self, value: float) -> None:
def set_gamma(self, value: float) -> None:
def set_zoom(self, value: float) -> None:
def set_focal_distance(self, value: float) -> None:
def get_value_trackers(self) -> list[ValueTracker]:
```

| 引数 / 戻り値 | 型 | 説明 |
| --- | --- | --- |
| `value` (5つの `set_*`) | `float` | **任意の数値を受け付け**ます: `set_phi`/`set_theta`/`set_gamma` はラジアン(しばしば `DEGREES` を使用)、`set_zoom` は倍率、`set_focal_distance` は長さの単位。すべて**即座に**反映されます(アニメーションなし) |
| 5つの `get_*` | `float` | 現在のビューを読み取り、`float` を返します |
| `get_value_trackers()` | `list[ValueTracker]` | 5つのトラッカー `[phi, theta, focal_distance, gamma, zoom]` を返します。トラッカーを `animate` するとアニメーション付きのビュー変更になります |

#### サンプル: get_* / set_* / get_value_trackers

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ViewZoomDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # シーンメソッドは内部的にself.playを呼ぶので、先にウィンドウへ接続します
        cam = self.camera   # ThreeDSceneに内蔵のThreeDCamera
        axes = ThreeDAxes()   # 既定の3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("get_phi / get_theta / get_gamma / get_zoom / get_focal_distance", font_size=22, color=YELLOW)   # 上部のキャプション
        cam.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルを画面の上端へ移動
        info = Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN)   # 5つのビューパラメータの読み取り値
        cam.add_fixed_in_frame_mobjects(info)   # 読み取り値も画面に固定
        self.add(axes, cube, cap, info)   # 軸、立方体、タイトル、読み取り値をシーンに追加
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   # ビューを明示的に設定
        win.play(FadeIn(cube), run_time=0.5)   # 立方体がフェードイン
        cam.set_focal_distance(18.0)   # 焦点距離を変更: 即座に反映
        cam.set_zoom(1.15)   # ズームを変更: 即座に反映
        info.become(Text("phi=%.2f theta=%.2f gamma=%.2f zoom=%.2f focal=%.1f" % (
            cam.get_phi(), cam.get_theta(), cam.get_gamma(), cam.get_zoom(), cam.get_focal_distance()),
            font_size=24, color=WHITE).next_to(cap, DOWN))   # 読み取り値を更新
        win.play(Wait(1.2))   # 1.2秒ホールドしてズームインした画像を確認
        win.close()   # RTMウィンドウを閉じる


class ViewTrackerDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # シーンメソッドは内部的にself.playを呼ぶので、先にウィンドウへ接続します
        cam = self.camera   # ThreeDSceneに内蔵のThreeDCamera
        axes = ThreeDAxes()   # 既定の3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("get_value_trackers()[1].animate.set_value(-1.2)", font_size=26, color=YELLOW)   # 上部のキャプション
        cam.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルを画面の上端へ移動
        self.add(axes, cube, cap)   # 軸、立方体、タイトルをシーンに追加
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   # ビューを明示的に設定
        trackers = cam.get_value_trackers()   # 5つのValueTracker: phi, theta, focal_distance, gamma, zoom
        win.play(FadeIn(cube), run_time=0.5)   # 立方体がフェードイン
        win.play(trackers[1].animate.set_value(-1.2), run_time=1.0)   # thetaトラッカーをアニメーション: カメラが軌道運動
        win.play(Wait(0.6))   # 0.6秒ホールドして終了
        win.close()   # RTMウィンドウを閉じる


class ViewAngleDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # シーンメソッドは内部的にself.playを呼ぶので、先にウィンドウへ接続します
        cam = self.camera   # ThreeDSceneに内蔵のThreeDCamera
        axes = ThreeDAxes()   # 既定の3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("set_phi(0.6) / set_gamma(0.25)", font_size=28, color=YELLOW)   # 上部のキャプション
        cam.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルを画面の上端へ移動
        self.add(axes, cube, cap)   # 軸、立方体、タイトルをシーンに追加
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   # ビューを明示的に設定
        win.play(FadeIn(cube), run_time=0.5)   # 立方体がフェードイン
        cam.set_phi(0.6)   # 極角を変更: 即座に反映、より浅い上からの見下ろし
        cam.set_gamma(0.25)   # ロール角を変更: 即座に反映、ビュー軸周りに画像が回転
        win.play(Wait(1.2))   # 1.2秒ホールドしてジャンプ後のビューを確認
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 各セグメントが一種類の使い方を示します。

- セグメント1は5つのビューパラメータを画面に読み取ります。`set_focal_distance(18.0)` + `set_zoom(1.15)` の2行で画像が**即座に**近づき、読み取り値も `zoom=1.15 focal=18.0` に同期更新されます。
- セグメント2はトラッカーを操作します。`get_value_trackers()` は5つの `ValueTracker` を `[phi, theta, focal_distance, gamma, zoom]` の順で返し、インデックス1のthetaトラッカーをアニメーションするとカメラが滑らかにシーンを周回します。
- セグメント3は即時のビュージャンプを示します。`set_phi(0.6)` でカメラがより浅い角度から見下ろし、`set_gamma(0.25)` でビュー軸周りに画像が回転します。両方の行がワンステップで反映され、遷移アニメーションはありません。

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-view.mp4" controls width="560"></video>

> 注意:
>
> - すべての `set_*` は即時のジャンプです。滑らかな遷移にはトラッカーを `animate` するか(セグメント2)、`ThreeDScene` の `move_camera` を使用します( [ThreeDScene](../特殊シーン/02-ThreeDScene-3Dシーン.md) ページ参照)。
> - トラッカーは通常の `ValueTracker` であり、`AnimationGroup` に入れて他のアニメーションと同時に再生することもできます。
> - 角度は常にラジアンです。手書きで `0.6` と書いても `70 * DEGREES` と書いても、どちらもラジアン値です。

### ThreeDCamera.add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, use_static_center_func: bool = False, center_func: Callable[[], Point3D] | None = None) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 固定(または解除)するオブジェクト |
| `use_static_center_func` | `bool` | `False` | `add_fixed_orientation_mobjects` のみ: 呼び出し時点の中心に回転中心を固定します(フレームごとの `get_center` 計算を1回節約) |
| `center_func` | `Callable[[], Point3D] \| None` | `None` | `add_fixed_orientation_mobjects` のみ: 向きロック用のカスタム回転中心 |

**戻り値**: いずれも何も返しません。`add_fixed_in_frame_mobjects` は**オブジェクトを画面に固定**します(位置と向きの両方がロックされ、カメラがどのように回転しても動きません。3Dシーンのタイトルや数式に適しています)。`add_fixed_orientation_mobjects` は**向きのみ**をロックします(オブジェクトは3D空間に留まり遠近法に従いますが、通常の3Dオブジェクトのように完全に裏返ることはありません)。`remove_*` はそれを解除します。

#### サンプル: add_fixed_in_frame_mobjects / add_fixed_orientation_mobjects

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # move_cameraは内部的にself.playを呼ぶので、先にウィンドウへ接続します
        cam = self.camera   # ThreeDSceneに内蔵のThreeDCamera
        axes = ThreeDAxes()   # 既定の3D軸
        cube = Cube(side_length=1.2).set_color(BLUE)   # 参照用の青い立方体
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   # 画面固定を示すタイトル
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   # 向きロックを示すラベル
        tag.next_to(cube, UP)   # ラベルを立方体の上の3D空間に配置
        cam.add_fixed_in_frame_mobjects(title)   # タイトル: 位置と向きの両方を画面にロック
        title.to_edge(UP)   # タイトルを画面の上端へ移動
        cam.add_fixed_orientation_mobjects(tag)   # ラベル: 向きのみロックし、位置は3D空間に残る
        self.add(axes, cube, tag, title)   # 4つのオブジェクトをシーンに追加: カメラのadd_fixed_*は描画モードを登録するだけで、追加はしてくれません
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   # ビューを明示的に設定
        win.play(Wait(0.8))   # 0.8秒ホールドして2つのオブジェクトの位置を確認
        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   # 90°周回: タイトルは動かず、ラベルは立方体と共に画面上を移動
        win.play(Wait(0.4))   # 0.4秒ホールド
        cam.remove_fixed_in_frame_mobjects(title)   # 画面固定を解除
        cam.remove_fixed_orientation_mobjects(tag)   # 向きロックを解除
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   # もう一度周回: 両方のオブジェクトが通常の3Dオブジェクトになる
        win.play(Wait(0.4))   # 0.4秒ホールドして終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 立方体の上の3D空間に緑のラベルを配置し、黄色のタイトルを画面の上端に固定します。その後 `move_camera` で90°周回します。タイトルは動かず、ラベルは立方体と共に画面上を移動しながら向きは維持されて倒れません。

その後 `remove_fixed_*` で両方のロックを解除し、もう一度周回します。今度は両方のテキストが通常の3Dオブジェクトになり、ビューと一緒に傾きます。ロックあり・なしの違いは明らかです。

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-fixed.mp4" controls width="560"></video>

> 注意:
>
> - **カメラの `add_fixed_*` は描画モードを登録するだけで、オブジェクトをシーンに追加してはくれません**。`self.add` を忘れると全く表示されません(そのためサンプルでは意図的にタイトルも `self.add` に入れています)。`ThreeDScene` にも同名のシーンメソッドがあり、そのバージョンは途中で自動的に追加してくれます。どちらか一方を選んでください。
> - 向きロックされたオブジェクトの位置は依然として3D空間にあり、遠近法の歪みによって少し傾いて見えます。これは正常です。

### ThreeDCamera.project_point / project_points

```python
def project_point(self, point: Point3D) -> Point3D:
def project_points(self, points: Point3D_Array) -> Point3D_Array:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `point` / `points` | `Point3D` / `Point3D_Array` | — | 投影する3D点(単一の座標または座標の配列) |

**戻り値**: **現在のビュー**に従って投影された画面座標(`[x, y, z]` 配列。`project_points` は点ごとに1行を返します)。注釈のために3D位置を画面座標へ変換する際によく使われます。

#### サンプル: project_point / project_points, exponential_projection

```python
from functools import partial

from real_time_manim import (
    BLUE, GREEN, WHITE, YELLOW,
    DEGREES, DOWN, LEFT, ORIGIN, OUT, RIGHT, UP,
    Cube, FadeIn, Text, ThreeDAxes, ThreeDCamera, ThreeDScene,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ProjectDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # シーンメソッドは内部的にself.playを呼ぶので、先にウィンドウへ接続します
        cam = self.camera   # ThreeDSceneに内蔵のThreeDCamera
        axes = ThreeDAxes()   # 既定の3D軸
        cap = Text("project_point(ORIGIN) / project_points([ORIGIN, RIGHT, UP])", font_size=22, color=YELLOW)   # 上部のキャプション
        cam.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルを画面の上端へ移動
        self.add(axes, cap)   # 軸とタイトルをシーンに追加
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   # ビューを明示的に設定
        p1 = cam.project_point(ORIGIN)   # 原点の投影座標
        pts = cam.project_points([ORIGIN, RIGHT, UP])   # 3点の投影座標
        info = Text("origin=(%.2f, %.2f)  right=(%.2f, %.2f)  up=(%.2f, %.2f)" % (
            p1[0], p1[1], pts[1][0], pts[1][1], pts[2][0], pts[2][1]),
            font_size=24, color=WHITE).next_to(cap, DOWN)   # 投影結果を画面に表示
        cam.add_fixed_in_frame_mobjects(info)   # 読み取り値を画面に固定
        self.add(info)   # 読み取り値をシーンに追加
        win.play(Wait(1.2))   # 1.2秒ホールドして投影値を確認
        win.close()   # RTMウィンドウを閉じる


class ExponentialDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimウィンドウを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   # シーンメソッドは内部的にself.playを呼ぶので、先にウィンドウへ接続します
        cam = self.camera   # ThreeDSceneに内蔵のThreeDCamera
        axes = ThreeDAxes()   # 既定の3D軸
        near = Cube(side_length=1.2).set_color(BLUE)   # 近い立方体
        far = Cube(side_length=1.2).set_color(GREEN).shift(DOWN * 2.5 + RIGHT * 2.5)   # 遠い立方体
        cap = Text("exponential_projection=False", font_size=28, color=YELLOW)   # 上部のキャプション
        cam.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルを画面の上端へ移動
        self.add(axes, near, far, cap)   # 軸、2つの立方体、タイトルをシーンに追加
        self.set_camera_orientation(phi=70 * DEGREES, theta=-60 * DEGREES)   # ビューを明示的に設定
        cam.set_focal_distance(6.0)   # 焦点距離を縮めて強い遠近感に: 2つの投影の違いが現れます
        win.play(FadeIn(near, far), run_time=0.5)   # 2つの立方体がフェードイン
        win.play(Wait(0.8))   # 0.8秒ホールドして通常の投影を確認
        cam.exponential_projection = True   # 指数投影に切り替え: 遠くの物体が過剰に拡大されなくなります
        cap.become(Text("exponential_projection=True", font_size=28, color=YELLOW).to_edge(UP))   # キャプションを入れ替え
        win.play(Wait(1.0))   # 1.0秒ホールドして比較
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: セグメント1は原点と2つの単位ベクトル `RIGHT` と `UP` を画面座標に投影して表示します。投影は**現在のビュー**に対して計算されるため、角度付きビューを設定した後で尋ねることにのみ意味があります。

セグメント2は焦点距離を6.0に縮めて遠近感を強めます。前半は通常の投影(線形遠近法)で、遠い緑の立方体が誇張されて大きく見えます。途中で `exponential_projection` を `True` に切り替えると、遠くの物体が即座に通常サイズに縮みます。これが2つの投影式の違いです。

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/03-ThreeDCamera-project.mp4" controls width="560"></video>

> 注意:
>
> - `project_*` は現在の投影行列の下での座標を返し、ビューが回転すると値も即座に変わります。読み取り値と画像は常に一致します。
> - `exponential_projection` は実行時に代入した瞬間から反映され、焦点距離が小さいほど(遠近感が強いほど)2つの投影の違いが顕著になります。既定の線形投影で十分であり、指数投影は超広角の深いシーンでのみ検討する価値があります。

### ThreeDCamera.capture_mobjects

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | キャプチャするオブジェクト |
| `**kwargs` | `Any` | — | `get_mobjects_to_display` へ転送されます |

**戻り値**: なし。上流の意味論: まず現在のビューに対する回転行列を更新し、その後オブジェクトをカメラのピクセル配列に「撮影」します。

**動画なし**: これはCairoピクセルキャプチャパイプラインの入口です。RTMはVulkanベクターレンダリングを使用し、撮影先のピクセル配列がありません。[Camera](01-Camera-Cairo-ベースカメラ.md) ページの `capture_*` ファミリーと同じです。

その他の低頻度メソッドのうち、`get_rotation_matrix`(現在の3×3回転行列)と上記の `project_*` は純粋な計算であり常に利用可能です。`add_fixed_*` については対応する節を参照してください。

---

関連: [ThreeDScene](../特殊シーン/02-ThreeDScene-3Dシーン.md), [Camera](01-Camera-Cairo-ベースカメラ.md), [MovingCamera](02-MovingCamera-可動カメラ.md), [シーンの基本](../シーン/01-シーンの基本.md)
