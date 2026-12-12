# MovingCamera (可動カメラ)

ビューファインダー `frame` を追いかけるカメラです。`frame` がどこにあっても、どんなに大きくても、その空間の一部を映し出します。このページでは、カメラ**自身**のコンストラクタ引数、属性、`auto_zoom` について扱います。パン・ズーム・ティルトのためのビューファインダーのアニメーション（`frame.animate`、`Restore`）は [MovingCameraScene](../特殊シーン/01-MovingCameraScene-カメラのパンとズーム.md) のページで扱います。

## 引数

### class MovingCamera (コンストラクタ引数)

```python
def __init__(self, frame: Mobject | None = None, fixed_dimension: int = 0, default_frame_stroke_color: ManimColor = WHITE, default_frame_stroke_width: int = 0, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `frame` | `Mobject \| None` | `None` → `ScreenRectangle(height=config.frame_height)` | ビューファインダーとなるモブジェクト。**渡さないでください**。渡したとしても、`Camera.__init__` がデフォルトにリセットします。コンストラクションの最後に `frame_height`/`frame_width`/`frame_center` を順に書き込むため、カスタムのビューファインダーは 8.0×14.222 に引き戻され、原点に移動されます。実測では、渡しても渡さなくても同じです（両エンジンでバイト単位で同一の画像になります）。 |
| `fixed_dimension` | `int` | `0` | フレーム調整時に固定される辺（0 = 幅から高さを導出）。**渡さないでください**。0.21 では格納されますが未使用です（それを読み取るコードはコメントアウトされています）。何を渡しても画像は変わりません。 |
| `default_frame_stroke_color` | `ManimColor` | `WHITE` | ビューファインダーのストローク色。ビューファインダー自身のストロークに影響します。デフォルトではフレームはシーンに含まれず、描画もされません。明示的に `self.add(self.camera.frame)` としてストロークが可視の場合、**RTM はそれを描画します**。 |
| `default_frame_stroke_width` | `int` | `0` | ビューファインダーのストローク幅。上記と同じです（デフォルトの `0` はピクセル出力がなく、既存のレンダリングに変更はありません）。 |
| `**kwargs` | `Any` | — | `Camera.__init__` に転送されます（例: `background_color`、[Camera](01-Camera-Cairo-ベースカメラ.md) を参照）。 |

**戻り値**: なし（インスタンスを構築します）。共通の属性（すべて読み書き可能。次のセクションを参照）: `frame_height`、`frame_width`、`frame_center`。`frame` 自体がビューファインダーのモブジェクトです（パン・ズーム・ティルトはこれを変更します。MovingCameraScene のページを参照）。

このセクションにビデオがない理由: `frame` は `Camera.__init__` によってデフォルトに引き戻され、`fixed_dimension` は格納されるだけで未使用です（両エンジン共通）。2つのストロークパラメータは、明示的に `self.camera.frame` をシーンに `add` した場合にのみビューファインダーを描画しますが、デフォルトのストローク幅 0 と塗り 0 のフレームはどちらのエンジンでもピクセル出力を生成しないため、デフォルト値でセグメントをレンダリングしても違いは見えません。

ちなみに、`Scene` の `camera_class` は**クラス**のみを受け取り、レンダラーは引数なしの `camera_class()` 呼び出しでカメラを構築します。コンストラクタ引数を本当に渡すには `functools.partial(MovingCamera, ...)` またはデフォルトをオーバーライドするサブクラスを使う必要がありますが、これらのパラメータのためにはその努力は価値がありません。

### MovingCamera.frame_height / frame_width / frame_center (プロパティ)

```python
def frame_height(self) -> float:
def frame_height(self, frame_height: float) -> None:
def frame_width(self) -> float:
def frame_width(self, frame_width: float) -> None:
def frame_center(self) -> Point3D:
def frame_center(self, frame_center: Point3DLike | Mobject) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `frame_height` | `float` | `8.0` | 現在の画像の高さ（manim 単位）。**任意の正の数**を受け付けます。`frame_width` と**一緒に** 16:9 のペアで代入することが比例ズームになります。 |
| `frame_width` | `float` | `14.222` | 現在の画像の幅。**任意の正の数**を受け付けます。単独で変更すると画像が歪みます（注を参照）。 |
| `frame_center` | `Point3DLike` または `Mobject` | `[0, 0, 0]`（画像の中心） | ビューファインダーの中心。**任意の座標**を受け付けます。また、モブジェクトを直接渡すこともできます（カメラがそこへパンします）。 |

**戻り値**: ゲッターは `float` / `Point3D` を返し、セッターは何も返しません（即座に反映されます）。

#### サンプル: frame_height / frame_width / frame_center

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameScaleDemo(MovingCameraScene):
    HEIGHT = 4.0   #見たい画像の高さ: 2.0 に変更して再度実行すると 4 倍ズームインします

    def construct(self):
        win = MLWindow(1920, 1080)   #RTM ウィンドウを作成
        win.scene = self   #manim のウィンドウ "self" を RTM のウィンドウ "win" にバインド
        cam = self.camera   #MovingCameraScene に組み込まれた可動カメラ
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5)   #左側のターゲット
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #右側のターゲット
        info = Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6)   #ビューファインダーの高さと幅（画像内に配置: ズームイン後、端に張り付くラベルは画面外に出ます）
        self.add(a, b, info)   #2つの正方形と表示をシーンに追加
        win.play(FadeIn(a, b), run_time=0.5)   #2つの正方形がフェードイン: この時点ではまだデフォルトのフレーム
        win.play(Wait(0.4))   #0.4秒保持
        cam.frame_height = self.HEIGHT   #高さを変更
        cam.frame_width = self.HEIGHT * 16 / 9   #16:9 に合わせて幅を変更: ペアでの代入のみが比例ズームになります
        info.become(Text("frame: %.2f x %.2f" % (cam.frame_height, cam.frame_width),
                    font_size=28, color=WHITE).move_to(UP * 1.6))   #表示を更新
        win.play(Wait(1.0))   #1.0秒保持してズームインした画像を見る
        win.close()   #RTM ウィンドウを閉じる


class FrameCenterDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM ウィンドウを作成
        win.scene = self   #manim のウィンドウ "self" を RTM のウィンドウ "win" にバインド
        cam = self.camera   #MovingCameraScene に組み込まれた可動カメラ
        a = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 4)   #左側のターゲット
        b = Square(color=RED).set_stroke(width=4).shift(RIGHT * 4)   #右側のターゲット
        info = Text("frame_center = ORIGIN", font_size=28, color=WHITE).to_edge(UP)   #ビューファインダー中心
        self.add(a, b, info)   #2つの正方形と表示をシーンに追加
        win.play(FadeIn(a, b), run_time=0.5)   #2つの正方形がフェードイン
        win.play(Wait(0.4))   #0.4秒保持
        cam.frame_center = b   #ビューファインダーの中心を赤い正方形に移動（座標配列も受け付けます）
        info.become(Text("frame_center = red square", font_size=28, color=WHITE).to_edge(UP))   #表示を更新
        win.play(Wait(1.0))   #1.0秒保持: カメラが右へパン
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作: 最初のセグメントでは、デフォルトのフレーム（`8.00 × 14.22`）で5ユニット離れた2つの正方形を表示し、その後 `frame_height` を 4.0、`frame_width` を 16:9 の 7.11 に設定します。両方を代入することがクリーンな比例ズームになります。画像は即座に 2 倍のクローズアップになり、表示も同時に更新されます。

2番目のセグメントはパンを実演します。`cam.frame_center = b` はビューファインダー全体の中心を赤い正方形に移動します（この行は座標配列、例えば `cam.frame_center = [4, 0, 0]` も受け付けます）。画像は右へパンし、赤い正方形が中央に来て、青い正方形は視界から外れます。

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-frame_props.mp4" controls width="560"></video>

> 注意:
>
> - `frame_height`/`frame_width` は2つの**独立した**セッターです。**片方だけ**を変更するとビューファインダーが 16:9 から引き伸ばされます。CE は2軸を別々にスケールし（画像が歪む）、RTM は高さに比例してスケールし幅を完全に無視するため、2つのエンジンで結果が異なります。
> - 安全な比例ズームには: サンプルのように 16:9 のペアで代入するか、`frame.animate.set(width=...)` を使用します（自動的に 16:9 にロックされます。MovingCameraScene のページを参照）。
> - 表示テキストを画像内に配置する（`move_to(UP * 1.6)`）のも小さな落とし穴です。ズームイン後、端に張り付く `to_edge(UP)` テキストは画面外に消えます。

### MovingCamera.auto_zoom(mobjects, margin, only_mobjects_in_frame, animate)

```python
def auto_zoom(self, mobjects: Iterable[Mobject], margin: float = 0, only_mobjects_in_frame: bool = False, animate: bool = True) -> _AnimationBuilder | Mobject:
```

オブジェクトのグループにカメラを向け、それらをちょうど収めるようにズームします。XY 平面の 2D コンテンツに対してのみ有効です（カメラが回転している場合は不正確になります）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | フォーカスするオブジェクト。単一のモブジェクトでもリストでも動作します。 |
| `margin` | `float` | `0` | ビューファインダーの追加パディング（manim 単位）。任意の非負の数。**「タイトな方」の辺にのみ追加されます**（サイズは幅と高さのどちらが比率が大きいかで決まります）。 |
| `only_mobjects_in_frame` | `bool` | `False` | `True` の場合、**現在画面に表示されている**オブジェクトのみを考慮し、画面外のオブジェクトは無視します。 |
| `animate` | `bool` | `True` | `True` の場合は再生可能なアニメーションビルダーを返します（`win.play` に渡すため）。`False` の場合は即座に反映され、画像が直接そこへジャンプします。 |

**戻り値**: `animate=True` の場合は再生可能なアニメーションビルダー、それ以外の場合は更新されたビューファインダー。

#### サンプル: auto_zoom

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, Dot, FadeIn, MovingCameraScene, Square, Text, VGroup,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class AutoZoomAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM ウィンドウを作成
        win.scene = self   #manim のウィンドウ "self" を RTM のウィンドウ "win" にバインド
        cam = self.camera   #MovingCameraScene に組み込まれた可動カメラ
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #左側の正方形
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #右側の円
            Dot(color=YELLOW).shift(DOWN * 2),   #下の小さな点
        )   #3つのオブジェクトを1つのグループに
        self.add(group)   #3つのオブジェクトをシーンに追加
        win.play(cam.auto_zoom(group, margin=0.5), run_time=1.0)   #アニメーションで3つのオブジェクトをちょうど収めるようにズームイン
        win.play(Wait(0.6))   #0.6秒保持
        win.close()   #RTM ウィンドウを閉じる


class AutoZoomNoAnimDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM ウィンドウを作成
        win.scene = self   #manim のウィンドウ "self" を RTM のウィンドウ "win" にバインド
        cam = self.camera   #MovingCameraScene に組み込まれた可動カメラ
        group = VGroup(
            Square(color=BLUE).set_stroke(width=4).shift(LEFT * 2.5),   #左側の正方形
            Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5),   #右側の円
            Dot(color=YELLOW).shift(DOWN * 2),   #下の小さな点
        )   #3つのオブジェクトを1つのグループに
        self.add(group)   #3つのオブジェクトをシーンに追加
        cam.auto_zoom(group, margin=0.5, animate=False)   #animate=False: 即座に反映され、画像が直接そこへジャンプ
        win.play(Wait(1.0))   #1.0秒保持
        win.close()   #RTM ウィンドウを閉じる


class AutoZoomOnlyDemo(MovingCameraScene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTM ウィンドウを作成
        win.scene = self   #manim のウィンドウ "self" を RTM のウィンドウ "win" にバインド
        cam = self.camera   #MovingCameraScene に組み込まれた可動カメラ
        sq = Square(color=BLUE).set_stroke(width=4).shift(LEFT * 5)   #左に遠い正方形
        circ = Circle(color=RED).set_stroke(width=4).shift(RIGHT * 2.5)   #右側の円
        self.add(sq, circ)   #正方形と円をシーンに追加
        win.play(cam.auto_zoom(circ, margin=0.4), run_time=0.8)   #まず円にズームイン: 正方形はフレーム外へ
        win.play(cam.auto_zoom([circ, sq], margin=0.4, only_mobjects_in_frame=True), run_time=0.8)   #正方形は画面外なので無視され、カメラは動かない
        win.play(Wait(0.5))   #0.5秒保持
        win.play(cam.auto_zoom([circ, sq], margin=0.4), run_time=0.8)   #制限なし: 正方形も考慮され、カメラがズームアウト
        win.play(Wait(0.5))   #0.5秒保持して終了
        win.close()   #RTM ウィンドウを閉じる
```

このコードの動作: ビデオには順番に3つのセグメントがあります。

- 1つ目は3つのオブジェクト（正方形、円、小さな点）を1つのグループにまとめます。`cam.auto_zoom(group, margin=0.5)` は「ビューファインダーをそれらの周りに合わせる」アニメーションを返し、`win.play` で再生するとスムーズなズームインと0.5ユニットのパディングになります。
- 2つ目は同じグループと同じマージンを使いますが `animate=False` です。アニメーションは返されず、呼び出された瞬間に画像が直接ターゲットのビューにジャンプします。
- 3つ目は `only_mobjects_in_frame` を扱います。まず右側の円にズームインし（左の正方形をフレーム外に押し出し）、次に `[circle, square]` を `only_mobjects_in_frame=True` で呼び出します。正方形は画面外なので無視され、カメラは動きません。最後に制限を外して同じ呼び出しをすると正方形も考慮され、カメラがズームアウトして両方を収めます。

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/02-MovingCamera-auto_zoom.mp4" controls width="560"></video>

> 注意:
>
> - `auto_zoom` は `frame.animate` アニメーションビルダーを返し、動かすためには**必ず** `win.play` に渡す必要があります（`animate=False` の場合は単にビューファインダーを修正して返すので、`play` で包まないでください）。
> - `margin` は4辺それぞれに半分ずつ追加されるのではなく、比率がタイトな方の辺のサイズに全額加算されます。
> - `only_mobjects_in_frame=True` の典型的な用途は「現在のショットに既にあるものに集中し、画面外のオブジェクトに到達するためにカメラを動かさない」ことです。

---

関連項目: [Camera](01-Camera-Cairo-ベースカメラ.md), [MovingCameraScene](../特殊シーン/01-MovingCameraScene-カメラのパンとズーム.md), [ZoomedScene](../特殊シーン/03-ZoomedScene-ピクチャ-イン-ピクチャ-ズームシーン.md), [シーンの基本](../シーン/01-シーンの基本.md)
