# MovingCameraScene (カメラのパンとズーム)

カメラを動かせるシーン: ビューフレーム `self.camera.frame` は `ScreenRectangle` であり、これをアニメーションさせるとショットのパンとズームが行われる。`frame` が動いている限り、シーン全体が「動作中」とみなされ、フレームごとに再描画される。

## 引数

### class MovingCameraScene

```python
def __init__(self, camera_class: type[Camera] = MovingCamera, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `camera_class` | `type[Camera]` | `MovingCamera` | カメラクラス。**指定可能**: `MovingCamera`（既定）、`MultiCamera`（`frame` に加えて追加のズームカメラを1つ持つ）、その他の任意の `Camera` サブクラス。**非推奨**: `Camera` — `frame` を持たないため、パンとズーム全体が動作しなくなる |
| `**kwargs` | `Any` | — | `Scene.__init__` にそのまま渡される。**以下の4つのキーワードのみ**を渡せる（`camera_class` はすでに上の同名パラメータで使われている）。それ以外は `TypeError` を送出する |

> **戻り値**: なし（インスタンスを構築する）。

`**kwargs` が受け取る4つのキーワード:

| キーワード | 型 / 既定値 | 許容値 | 変更する価値は？ |
| --- | --- | --- | --- |
| `random_seed` | `int \| None` / `None`（`config.seed` を使用） | 任意の整数 | 変更してもよい。再現性のために1つの数値をハードコードすること。フレームの違いは下のサンプルにある |
| `always_update_mobjects` | `bool` / `False` | `True`, `False` | **変更する価値なし**: RTM は毎フレームアップデータを駆動し、テストでは両方の値が同一にレンダリングされる |
| `skip_animations` | `bool` / `False` | `True`, `False` | **変更する価値なし**: RTM は manim のスキップパスを通らず、`animate` は通常どおり実行され、フレームはテストで同一 |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` / `None` | 通常は空のまま | **変更する価値なし**: RTM はウィンドウと記録を自身で処理する。カスタムレンダラーは試されていないので、その轍を踏まないこと |

#### サンプル: `camera_class` の変更

ビューフレーム `self.camera.frame` は `camera_class` が `MovingCamera`（既定）のときのみ存在する。普通の `Camera` に切り替えると `frame` がなくなり、パンとズーム全体が動作しなくなる。

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CameraClassDemo(MovingCameraScene):
    CAM = MovingCamera   # カメラクラス: "Camera" に変更して再実行するとビューフレームが消える

    def __init__(self, **kwargs):
        super().__init__(camera_class=self.CAM, **kwargs)   # "camera_class" を Scene.__init__ に渡す

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインドする
        left = Square(color=BLUE, side_length=2).shift(LEFT * 4)   # フレーム左側の青い四角形
        right = Square(color=RED, side_length=2).shift(RIGHT * 4)   # フレーム右側の赤い四角形
        head = VGroup(
            Text(type(self.camera).__name__, font_size=16, color=YELLOW),   # 1行目: 現在のカメラクラス名
            Text("frame=%s" % hasattr(self.camera, "frame"), font_size=12, color=GREEN),   # 2行目: ビューフレームの有無
        ).arrange(DOWN, buff=0.08)   # 2行を縦に並べる
        head.move_to(left)   # 左の四角形の中に2行を配置。カメラがズームインすると一緒に拡大される
        self.add(left, right, head)   # 3つのオブジェクトをシーンに追加
        win.play(FadeIn(left), run_time=0.9)   # 左の四角形をフェードイン
        if hasattr(self.camera, "frame"):   # "MovingCamera" だけが "frame" を持つ。通常の "Camera" はこの分岐に入らない
            win.play(self.camera.frame.animate.set(width=5.5).move_to(left), run_time=1.5)   # フレームを幅4に縮めて左へ移動 = ズームイン
            win.play(self.camera.frame.animate.set(width=14.0).move_to(ORIGIN), run_time=1.5)   # フレームを幅14に拡大して中央へ戻す = ズームアウト
        win.play(Wait(1.6))   # 1.6秒待つ
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず RTM ウィンドウを開いて現在のシーンをバインドし、フレームの左右に1つずつ四角形を配置し、左の四角形の内側に「どのカメラを使っているか」と「このカメラにビューフレームがあるか」の2行のテキストを置く。

再生中は左の四角形をフェードインし、`self.camera` に `frame` があるかどうかを確認する。あれば、フレームを幅4に縮めて左の四角形へ移動させ（ズームイン）、次に幅14に拡大して中央へ戻す（ズームアウト）。なければ何もせず1.6秒待つだけである。つまり `CAM` を `Camera` に変更して再実行するとパンとズームは起こらず、2行の表示が `frame=True` から `frame=False` に変わる。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_class.mp4" controls width="560"></video>

> 注意: `MLWindow(w, h)` は要求したサイズのまま出力されます。合法でも未テストの組み合わせでは1行の通知が表示され、範囲外のサイズは `OutputFormatError` を送出します。
>
> 2つのラベルは四角形の**内側**（ワールド座標）に置かれるため、カメラがズームインすると四角形と一緒に拡大される。これはまさに「カメラが本当に動いている」ことの証明である。
>
> また、`Camera` に切り替えた後は `self.camera.frame` が存在せず、サンプルは `hasattr` の分岐にフォールバックする。自分のコードで `self.camera.frame` を直接書くと `AttributeError` が発生する。

#### サンプル: `**kwargs` の変更

`**kwargs` はそのまま `Scene.__init__` に渡される。`random_seed` は乱数列を変更し、それが直接目に見える。テストでは `always_update_mobjects` / `skip_animations` は RTM のフレームを変更しない（このセクション冒頭の `**kwargs` 表を参照）。

```python
import random
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)

from real_time_manim.vulkan_bind import MLWindow, Wait

class RandomSeedDemo(MovingCameraScene):
    SEED = 1   # 乱数シード: 7 に変更して再実行すると、四角形の列の色順が変わる

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   # "random_seed" を Scene.__init__ に渡す

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインドする
        tag = Text("random_seed=%d" % self.SEED, font_size=40, color=YELLOW).to_edge(UP)   # 現在のシードを画面上部に表示
        order = [0, 1, 2, 3, 4]   # インデックスリスト 0〜4 を準備
        random.shuffle(order)   # シャッフル。結果はコンストラクタ引数 "random_seed" で決まる
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   # 5色
        g = VGroup(*[Square(color=colors[i], side_length=1.1) for i in order])   #create squares in shuffled order
        g.arrange(RIGHT, buff=0.3).next_to(tag, DOWN, buff=1.0)   #lay out left to right; colour order = shuffled order
        order_txt = Text("shuffle order = %s" % " ".join(str(i) for i in order),
                         font_size=24, color=WHITE).next_to(g, DOWN, buff=0.7)   #print the order too, so it is easy to compare
        self.add(tag, g, order_txt)   #add the label, the row of squares and the order note
        print("random_seed=%d shuffled order =" % self.SEED, order)   # 比較のため順序をコンソールに出力
        win.play(FadeIn(g), run_time=1.0)   # 列全体をフェードイン
        win.play(Wait(1.6))   # 1.6秒待つ
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: `random_seed` で決まる乱数列で `[0, 1, 2, 3, 4]` をシャッフルし、シャッフルされた順に左から右へ並べた5つの色付き四角形をフェードインする。現在のシードは画面上部に表示され、シャッフル結果はコンソールにも出力される。

このシーンには他の乱数源がないため、列の色順は単一の数値 `random_seed` だけで完全に決まる。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-random_seed.mp4" controls width="560"></video>

> 注意: `random_seed` は乱数にのみ影響し、アニメーション自体には影響しない。毎回同じ結果にしたい場合は `SEED` をハードコードすること。別の整数にすると別の並びになる。また、`Square` は既定では塗りなしのストロークのみである。塗りつぶすには自分で `.set_fill(color, 0.6)` を追加すること。

同じシーンでこの1つの数値だけを変えると、2つの動画はピクセル単位で異なる。一方、他のパラメータ（`always_update_mobjects`, `skip_animations` など）だけを変更しても RTM の出力フレームはバイト単位で同一になる:

| `**kwargs` | RTM での測定結果 |
| --- | --- |
| `random_seed` | フレームはシードに応じて変化する（上の表） |
| `always_update_mobjects` | 差なし: RTM は毎フレームアップデータを駆動する。manim の「静止した Wait が全てを凍結する」のとは異なる |
| `skip_animations` | 差なし: RTM は manim のスキップパスを通らず、`animate` は通常どおり実行される |

### self.camera.frame (ビューフレーム)

**機能**: カメラのビューフレーム mobject（`ScreenRectangle`）。これに対して `save_state()` / `animate.set(width=...)` / `Restore(...)` を呼ぶとショットのパンとズームが行われる。`MovingCamera` が提供し、独自のコンストラクタ引数は持たない。

直接読み書きできるプロパティは以下の通り（`.animate` で変更するとカメラの動きになる）:

| 引数 | 型 | 既定値 | 許容値 | 変更する価値は？ |
| --- | --- | --- | --- | --- |
| `width` | `float` | `14.222` | 任意の正の数、一般的には `2` 〜 `14` | 変更してもよい（ズームはまさにこれ）。オブジェクトが1つも収まらないほど小さくすると画面全体が真っ黒になる |
| `height` | `float` | `8.0` | 任意の正の数 | **直接設定する価値なし**: `width` / `height` は16:9に固定されており、一方を変更するともう一方が自動的に従う（`width=4` → `height=2.25`） |
| 位置（`move_to()` / `shift()`） | `Point3DLike` | `[0, 0, 0]`（フレーム中心） | 任意の座標 | 変更してもよい（パンはまさにこれ）。`center()` はメソッドであり代入できないことに注意 |

**戻り値**: プロパティ自体は `ScreenRectangle` であり、その位置とサイズを読み書きできる（既定は `height=8.0`, `width=14.222`）。

#### サンプル: `self.camera.frame`

`set(width=...)` はズームのみを変更し、`move_to(...)` は中心のみを変更する。2つの役割は明確に分離されている。`save_state()` + `Restore(...)` でカメラを初期の全体表示に戻す。

```python
from real_time_manim import (
    MovingCameraScene, MovingCamera, Camera,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    FadeIn, Restore,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class FrameDemo(MovingCameraScene):
    WIDTH = 4.0   # ビューフレームの幅: 2.0 にするとより近いステップ、14.0 にすると全体表示

    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という manim シーンを "win" という RTM ウィンドウにバインドする
        a = Square(color=BLUE, side_length=0.9).shift(LEFT * 0.55)   # 左のターゲット
        b = Square(color=RED, side_length=0.9).shift(RIGHT * 0.55)   # 右のターゲット
        t = Text("width=%.1f" % self.WIDTH, font_size=32, color=WHITE)   # 現在のビューフレーム幅を表示

        def pin(m):   # ラベルをビューフレームの下端に保ち、フレーム幅に合わせてスケールするため、画面上のサイズは変わらない
            m.width = self.camera.frame.width * 0.28
            m.move_to(self.camera.frame.get_bottom() + UP * (
                m.height * 0.5 + self.camera.frame.height * 0.08))

        t.add_updater(pin)   # 幅ラベルをビューフレーム下端に固定
        self.add(a, b, t)   # 3つのオブジェクトをシーンに追加
        print("initial frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # 既定の高さ8.0、幅14.222
        self.camera.frame.save_state()   # 現在の全体表示状態を記憶し、後で Restore で戻せるようにする
        win.play(self.camera.frame.animate.set(width=self.WIDTH), run_time=1.5)   # 幅のみ変更 = ズームのみ。フレーム中心は動かない
        win.play(self.camera.frame.animate.move_to(a), run_time=1.5)   # 中心のみ変更 = パンのみ。ズームは変わらない
        print("after frame: height=%.3f width=%.3f" % (
            self.camera.frame.height, self.camera.frame.width))   # 幅は上で設定した値のままで、中心は a に移動
        win.play(Restore(self.camera.frame), run_time=1.5)   # save_state から全体表示に戻る
        win.play(Wait(1.6))   # 1.6秒待つ
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: まず左右に1つずつ四角形を置き、下端にカメラに追従する幅ラベルを配置し、ビューフレームの初期サイズ（`height=8.0`, `width=14.222`）を出力する。その後 `save_state()` で全体表示を記憶する。

その後、順に3つのステップを実行する — `width` のみ変更（フレーム中心は動かずズームのみ）、`move_to` のみ変更（ズームは変わらずパンのみ）、`Restore` で元の全体表示へ一気に戻る。最後に0.5秒待って終了する。コンソールにはズーム前後のサイズが出力され、幅が `WIDTH` になり、高さが16:9に従って自動的に変わることがわかる。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/01-MovingCameraScene-camera_frame.mp4" controls width="560"></video>

> 注意: ビューフレームは16:9なので、`set(width=...)` は `height` を自動計算する（`width=4` → `height=2.25`）。したがって `height` を自分で変更してはならない。アスペクト比が崩れる。
>
> ズームインしすぎないこと。`width` が小さすぎてオブジェクトが1つも収まらないと画面全体が真っ黒になる。サンプルでは2つの四角形を `±1.5` に配置しているので、`width=2.0` でも何かがフレーム内に残る。
>
> 幅ラベルはビューフレームの下端に固定され、フレーム幅に合わせてスケールするため、どのようにズームしても画面上では常に同じサイズに見える。

3つのビューフレーム幅は目に見えて異なるフレームを生成する。各クリップで `move_to(a)` は中心のみを動かし、`Restore` はズームと中心の両方をリセットする。

---

関連: [MovingCamera](../カメラ/02-MovingCamera-可動カメラ.md), [ZoomedScene](03-ZoomedScene-ピクチャ-イン-ピクチャ-ズームシーン.md), [シーンの基本](../シーン/01-シーンの基本.md)
