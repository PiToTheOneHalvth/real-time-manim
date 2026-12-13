# ZoomedScene (ピクチャ・イン・ピクチャ ズームシーン)

ピクチャ・イン・ピクチャのズームシーンです。`MovingCameraScene` のサブクラスであり、組み込みの「ズームカメラ」（`self.zoomed_camera`、それ自体が `MovingCamera`）と、ズーム結果を表示する小さなウィンドウ（`self.zoomed_display`）を備えています。`setup()` が両方のオブジェクトを自動的に作成します。

ズームが有効になると、小さなウィンドウにはズームカメラが捉えたものが表示され続けます。ビューフレームを小さなターゲットの上に置くと、そのターゲットがウィンドウ内で拡大されます。RTM テストでは、ピクチャ・イン・ピクチャの一連の動作がすべて機能します（`animate=True` の登場アニメーションや手動シーケンスを含む）。

## 引数

### class ZoomedScene

```python
def __init__(self, camera_class: type[Camera] = MultiCamera, zoomed_display_height: float = 3, zoomed_display_width: float = 3, zoomed_display_center: Point3DLike | None = None, zoomed_display_corner: Vector3D = UP + RIGHT, zoomed_display_corner_buff: float = DEFAULT_MOBJECT_TO_EDGE_BUFFER, zoomed_camera_config: dict[str, Any] = {"default_frame_stroke_width": 2, "background_opacity": 1}, zoomed_camera_image_mobject_config: dict[str, Any] = {}, zoomed_camera_frame_starting_position: Point3DLike = ORIGIN, zoom_factor: float = 0.15, image_frame_stroke_width: float = 3, zoom_activated: bool = False, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MultiCamera` | メインカメラのクラス。変更は**非推奨**です。メインカメラへの小さなウィンドウの登録は `MultiCamera` の `add_image_mobject_from_camera` に依存しています。 |
| `zoomed_display_height` | `float` | `3` | ズームウィンドウの高さ（スクリーン空間で、メインフレームとの比例関係はありません）。**任意の正の数**を受け付けます。 |
| `zoomed_display_width` | `float` | `3` | ズームウィンドウの幅。**任意の正の数**を受け付けます。サンプル2では `4` を使用しています。 |
| `zoomed_display_center` | `Point3DLike \| None` | `None` | 小ウィンドウの中心座標。`None`（デフォルト）の場合、`corner` によって配置されます。通常は空のままにしておきます。 |
| `zoomed_display_corner` | `Vector3D` | `UP + RIGHT` | 小ウィンドウが配置されるコーナー。** `UP + RIGHT`（右上、デフォルト）、`DOWN + LEFT`（左下）、その他の方向の組み合わせを受け付けます**。 |
| `zoomed_display_corner_buff` | `float` | `DEFAULT_MOBJECT_TO_EDGE_BUFFER` (`0.4`) | 小ウィンドウとコーナーの間の隙間。**正の数**を受け付けます。サンプル2では `0.3` を使用しています。 |
| `zoomed_camera_config` | `dict` | `{"default_frame_stroke_width": 2, "background_opacity": 1}` | ズームカメラ（ビューフレーム）の設定。通常はそのままにしておきます。 |
| `zoomed_camera_image_mobject_config` | `dict` | `{}` | 小ウィンドウの画像 `ImageMobject` の設定。通常は空のままにしておきます。 |
| `zoomed_camera_frame_starting_position` | `Point3DLike` | `ORIGIN` | ズームビューフレームの初期位置（オンにした直後に何がズームされるかを決定します）。変更することもできますが、サンプルではその場で `frame.move_to()` を使って移動させています。 |
| `zoom_factor` | `float` | `0.15` | ズーム倍率の逆数です。ビューフレームのサイズ = 小ウィンドウ × `zoom_factor`。つまり**値が小さいほどズームは大きくなります**。** `0.05` ～ `0.5` を受け付けます**。サンプルでは `0.15` と `0.08` を対比しています。 |
| `image_frame_stroke_width` | `float` | `3` | 小ウィンドウの白い枠線のストローク幅。** `0`（枠なし）～ `6` を受け付けます**。 |
| `zoom_activated` | `bool` | `False` | **手動での設定は非推奨**です。`activate_zooming()` によって管理されます。手動で `True` に設定すると登録ステップをスキップするだけで、即座に失敗します。 |
| `**kwargs` | `Any` | — | `MovingCameraScene.__init__` に転送されます（ビューフレームなど。[MovingCameraScene](01-MovingCameraScene-カメラのパンとズーム.md) を参照）。 |

> **戻り値**: なし（インスタンスを構築します）。

#### サンプル: コンストラクタ引数の変更

同じシーンと同じアニメーションセットで、コンストラクタ引数を4つだけ入れ替えます。デフォルトの段階（`0.15`、`3×3`、右上）と、より強力なもの（`0.08`、`4×2.5`、左下）です。

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # ズームなしでは読めない「小さくて密度の高い」ターゲット：小さなテキストとドット
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # 非常に小さなタイトルテキスト
        Dot(radius=0.04, color=GREEN),              # 2つの小さなドット
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # フレームの中央より左下に配置

class ZoomBase(ZoomedScene):
    LABEL = ""   # サブクラスがこのクリップのタイトルテキストを入れる
    KW = {}      # サブクラスが ZoomedScene.__init__ に渡すコンストラクタ引数を入れる

    def __init__(self, **kwargs):
        super().__init__(**self.KW, **kwargs)   # "KW" のキーを ZoomedScene.__init__ に渡す

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        target = make_target()   # ズームインする小さなターゲット
        self.add(target)   # シーンに追加（ここでは読めないほど小さい）
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # 上部のタイトルに現在のコンストラクタ引数を表示
        self.add(cap)   # シーンに追加（2D シーンではテキストはデフォルトで画面に固定される）
        self.activate_zooming(animate=False)   # ズームをオンにする：小ウィンドウが即座に表示され、アニメーションなし
        self.zoomed_camera.frame.move_to(target)   # 拡大鏡のビューフレームをターゲットの上に置く
        win.play(Wait(0.8))   # 0.8秒停止してズーム結果を見る
        win.play(target.animate.shift(RIGHT * 1.2), run_time=1.2)   # ターゲットを右に移動してビューフレームの外へ
        win.play(self.zoomed_camera.frame.animate.move_to(target), run_time=0.8)   # ビューフレームが追いかける
        win.play(Wait(0.4))   # 0.4秒停止して終了
        win.close()   # RTM ウィンドウを閉じる


class ZoomA(ZoomBase):
    LABEL = "zoom_factor=0.15 display 3x3 corner=UP+RIGHT"   # デフォルトの段階：フレームは15%
    KW = {"zoom_factor": 0.15,
          "zoomed_display_height": 3, "zoomed_display_width": 3,
          "zoomed_display_corner": UP + RIGHT}


class ZoomB(ZoomBase):
    LABEL = "zoom_factor=0.08 display 4x2.5 corner=DOWN+LEFT"   # より強力な段階：フレームは8% = 約12倍ズーム
    KW = {"zoom_factor": 0.08,
          "zoomed_display_height": 2.5, "zoomed_display_width": 4,
          "zoomed_display_corner": DOWN + LEFT, "zoomed_display_corner_buff": 0.3}
```

このコードの動作: 各クリップでは、読めないほど小さなターゲット（小さなテキストと2つの小さなドット）を配置し、`activate_zooming(animate=False)` で小さなウィンドウを即座に表示させ、ズームビューフレームが `move_to` でターゲットの上に移動すると、小さなウィンドウにすぐズーム画像が表示されます。次にターゲットがビューフレームの外へ右に移動し（ウィンドウは空白になります）、ビューフレームが `animate.move_to` で追いかけて再び位置を合わせます。

2つのクリップの唯一の違いはコンストラクタ引数です。1つ目はデフォルトの `0.15` / `3×3` / 右上、2つ目は `0.08` / `4×2.5` / 左下で `0.3` の余白、約12倍のズームです。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-zoom.mp4" controls width="560"></video>

> 注意: `zoom_factor` は「小ウィンドウに対するビューフレームの相対サイズ」なので、**値が小さいほどズームが大きくなります**（`0.15` ≈ 6.7倍、`0.08` ≈ 12.5倍）。「ズーム0.15倍」ではありません。
>
> ビューフレーム `self.zoomed_camera.frame` は `MovingCamera` のビューフレームそのものです。それに対する `.animate.move_to(...)` は拡大鏡がターゲットを追いかけるようにします（ターゲットが先にスライドアウトし、その後フレームが追いつくことがビューフレームが動いている証拠です）。
>
> 小ウィンドウの幅と高さはメインフレームと比例関係がまったくありません。何でも入力できます。コーナーを変更すると `zoomed_display_corner` だけが変わります。

### ZoomedScene.activate_zooming

```python
def activate_zooming(self, animate: bool = False) -> None:
```

ズームを有効にします。小さなウィンドウをメインカメラに登録し、前景レイヤーに配置し、`zoom_activated` を `True` に設定します。この後でのみ、`self.zoomed_camera.frame` が「拡大鏡のビューフレーム」となり、それを `animate` することでズーム先を選択できます。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `animate` | `bool` | `False` | `False`: 小さなウィンドウが1フレームで表示されます。`True`: まず「カメラが押し込まれる」アニメーション、次に「小さなウィンドウが飛び出す」アニメーションの2つの登場アニメーションが再生されます（内部的に `self.play` を使用するため、RTM では最初に `self.play = win.play` を設定してください）。 |

> **戻り値**: なし。

#### サンプル: `activate_zooming(animate)` の変更

同じシーンで `animate` パラメータだけを入れ替え、2つのクリップとして実行します。即座に表示 vs 登場アニメーションあり。

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # ズームなしでは読めない「小さくて密度の高い」ターゲット：小さなテキストとドット
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # 非常に小さなタイトルテキスト
        Dot(radius=0.04, color=GREEN),              # 2つの小さなドット
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # フレームの中央より左下に配置

class ZoomActivateBase(ZoomedScene):
    ANIMATE = False   # サブクラスでは True に変更して小ウィンドウの登場アニメーションを見る
    LABEL = ""        # サブクラスがこのクリップのタイトルテキストを入れる

    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # 両クラスとも zoom_factor は同じで、animate だけを比較する

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        self.play = win.play   # animate=True の場合、activate_zooming が内部で self.play を呼ぶため、先にウィンドウに接続する
        target = make_target()   # ズームインする小さなターゲット
        self.add(target)   # シーンに追加
        cap = Text(self.LABEL, font_size=28, color=YELLOW).to_edge(UP)   # 上部のタイトルに animate の値を表示
        self.add(cap)   # シーンに追加
        self.activate_zooming(animate=self.ANIMATE)   # False = 小ウィンドウが即座に表示; True = まずカメラを押し込み、その後ウィンドウが飛び出す
        self.zoomed_camera.frame.move_to(target)   # 拡大鏡のビューフレームをターゲットの上に置く
        win.play(Wait(0.8))   # 0.8秒停止してズーム結果を見る
        win.close()   # RTM ウィンドウを閉じる


class ZoomNoAnim(ZoomActivateBase):
    ANIMATE = False   # 小ウィンドウが直接表示される
    LABEL = "activate_zooming(animate=False)"


class ZoomAnim(ZoomActivateBase):
    ANIMATE = True   # 登場アニメーションを再生する
    LABEL = "activate_zooming(animate=True)"
```

このコードの動作: 基底クラスは `zoom_factor` を `0.15` に固定し、サブクラスだけが `ANIMATE` を切り替えます。最初のクリップでは `animate=False`: 小ウィンドウが1フレームで表示され、ビューフレームがまっすぐターゲットに移動してズームを開始します。2番目のクリップでは `animate=True`: まず「カメラが押し込まれる」アニメーション（ビューフレームが全画面からズームサイズまで縮小）が再生され、次に「小ウィンドウが飛び出す」アニメーション（ウィンドウがコーナーから展開）が再生され、アニメーションが終了して初めてターゲットに位置合わせされます。

2つのクリップは同じフレームで終了します。唯一の違いは小ウィンドウの登場の仕方です。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-activate.mp4" controls width="560"></video>

> 注意: `animate=True` の場合、`activate_zooming` は2つのアニメーションを連続して再生するため、RTM では最初に `self.play = win.play` を記述しておかないとアニメーションが再生されません。
>
> `activate_zooming` の前には小ウィンドウはまだメインカメラに登録されておらず、フレームにまったく表示されないため、`frame.move_to(target)` はその**後**に記述する必要があります。2つのサブクラスは1つのブール値のみが異なるので、`ANIMATE` を切り替えて並べて再実行できます。

### get_zoom_in_animation / get_zoomed_display_pop_out_animation / get_zoom_factor

これらはそれぞれ「カメラが押し込まれる」アニメーション、「小ウィンドウが飛び出す」アニメーション、現在のズーム倍率を返します。登場シーケンスを自分で組み立てたい場合は、`activate_zooming(animate=True)` の代わりにこの3つを使用します。

```python
def get_zoom_in_animation(self, run_time: float = 2, **kwargs: Any) -> ApplyMethod:
def get_zoomed_display_pop_out_animation(self, **kwargs: Any) -> ApplyMethod:
def get_zoom_factor(self) -> float:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `run_time` | `float` | `2` | 押し込みアニメーションの持続時間（`get_zoom_in_animation` のみ。サンプルでは `1.2` を使用）。 |
| `**kwargs` | `Any` | — | `ApplyMethod` に転送されます（両方のアニメーションメソッドが受け付けます。例: `run_time=0.8`）。 |

> **戻り値**: 2つのアニメーションメソッドは `ApplyMethod` を返します（`win.play` に渡して再生します）。`get_zoom_factor` は `float` のズーム倍率を返します（パラメータなし）。`= ビューフレームの高さ ÷ 小ウィンドウの高さ` として測定され、コンストラクタ引数 `zoom_factor` と一致します。

#### サンプル: `get_zoom_in_animation` の手動実行

`activate_zooming(animate=True)` の中の3つのステップを手動で実行し、ペースを完全に制御し、最後に `get_zoom_factor()` を表示します。

```python
from real_time_manim import ZoomedScene, Text, VGroup, Dot, \
    UP, DOWN, LEFT, RIGHT, YELLOW, GREEN, RED
from real_time_manim.vulkan_bind import MLWindow, Wait

def make_target():   # ズームなしでは読めない「小さくて密度の高い」ターゲット：小さなテキストとドット
    return VGroup(
        Text("RTM", font_size=22, color=YELLOW),   # 非常に小さなタイトルテキスト
        Dot(radius=0.04, color=GREEN),              # 2つの小さなドット
        Dot(radius=0.04, color=RED).shift(RIGHT * 0.18),
    ).arrange(DOWN, buff=0.1).shift(LEFT * 2 + DOWN * 0.8)   # フレームの中央より左下に配置

class ManualZoomDemo(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(zoom_factor=0.15, **kwargs)   # デフォルトの 0.15 段階

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインド
        self.play = win.play   # 以下の手動シーケンスのアニメーションはすべて win.play を通す
        target = make_target()   # ズームインする小さなターゲット
        self.add(target)   # シーンに追加

        # activate_zooming(animate=True) の3ステップを手動で行い、ペースを自分で制御する：
        self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)   # (1) 小ウィンドウをメインカメラに登録
        win.play(self.get_zoom_in_animation(run_time=1.2))   # (2) 「カメラが押し込まれる」：ビューフレームが全画面からズームサイズへ縮小
        win.play(self.get_zoomed_display_pop_out_animation(run_time=0.8))   # (3) 「小ウィンドウが飛び出す」：ウィンドウの位置から展開
        self.add_foreground_mobjects(self.zoomed_camera.frame, self.zoomed_display)   # ビューフレームと小ウィンドウを最前面に置く

        ratio = self.get_zoom_factor()   # ズーム倍率 = ズームビューフレームの高さ / 小ウィンドウの高さ
        print("get_zoom_factor() =", ratio)   # コンソールにズーム倍率を表示
        cap = Text("get_zoom_factor() = %.2f" % ratio,   # 画面上部にもコピーを表示
                   font_size=28, color=YELLOW).to_edge(UP)
        self.add(cap)   # シーンに追加
        self.zoomed_camera.frame.move_to(target)   # 拡大鏡のビューフレームをターゲットの上に置く
        win.play(Wait(0.8))   # 0.8秒停止してズーム結果を見る
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: `activate_zooming(animate=True)` を分解して自分で構築します。(1) `self.renderer.camera.add_image_mobject_from_camera(self.zoomed_display)` で小ウィンドウをメインカメラに登録します（これは `activate_zooming` が内部で最初に行うことです）。(2) `get_zoom_in_animation(run_time=1.2)` を再生して、ビューフレームが全画面からズームサイズまで縮小します。(3) `get_zoomed_display_pop_out_animation(run_time=0.8)` を再生して、小ウィンドウがコーナーから飛び出します。その後、`add_foreground_mobjects` でビューフレームと小ウィンドウを最前面レイヤーに配置します。

その後、`get_zoom_factor()` がコンソールと画面上部の両方にズーム倍率を表示し、最後にターゲットに位置合わせしてズーム結果を表示します。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/03-ZoomedScene-manual.mp4" controls width="560"></video>

> 注意: 3つのステップの順序は入れ替えられません。小ウィンドウは2つのアニメーションを再生する前に登録する必要があり、最後に `add_foreground_mobjects(...)` でビューフレームと小ウィンドウを最前面レイヤーに配置します。そうしないと、シーンのコンテンツが小ウィンドウの上に重なってしまいます。
>
> `get_zoom_in_animation` のデフォルトは `run_time=2` です。手動でシーケンスする場合は、ペースに合わせて独自の値を渡してください。
>
> `get_zoom_factor()` は実際に `0.15` を返します。これはコンストラクタ引数 `zoom_factor` の値（ビューフレームの高さ ÷ 小ウィンドウの高さ）と正確に一致します。

---

関連: [MovingCameraScene](01-MovingCameraScene-カメラのパンとズーム.md), [MovingCamera](../カメラ/02-MovingCamera-可動カメラ.md), [シーンの基本](../シーン/01-シーンの基本.md)
