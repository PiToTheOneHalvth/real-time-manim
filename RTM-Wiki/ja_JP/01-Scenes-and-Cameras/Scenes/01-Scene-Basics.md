# シーンの基本

RTM スクリプト = `Scene` をサブクラス化したクラス + オーバーライドした `construct()`。`setup()` が最初に実行され、共有オブジェクトを準備します。次に `construct()` が実行され、すべてのアニメーションはここに記述します。

RTM はこのプロセスをレコードモジュールから直接駆動します — `manim` コマンドラインを経由せず、`Scene.render` も経由しません。

## 引数

### class Scene (`__init__`)

```python
def __init__(self, renderer: CairoRenderer | OpenGLRenderer | None = None, camera_class: type[Camera] = Camera, always_update_mobjects: bool = False, random_seed: int | None = None, skip_animations: bool = False) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `renderer` | `CairoRenderer \| OpenGLRenderer \| None` | `None` | **渡さないでください**: RTM はウィンドウと録画を自前で引き受けるため、カスタムレンダラーは無意味です |
| `camera_class` | `type[Camera]` | `Camera` | このシーンが使用するカメラクラス。**任意の** `Camera` サブクラスを受け付けます。特殊シーンは自動的に差し替えます（例: [MovingCameraScene](../Special-Scenes/01-MovingCameraScene.md) は `MovingCamera` を使用）。通常は手動で渡しません |
| `always_update_mobjects` | `bool` | `False` | **変更は非推奨**: RTM の「静的 Wait」（フリーズかステップフレームカウントか）判定にのみ影響し、測定結果では差がありません |
| `random_seed` | `int \| None` | `None` (コンフィグの `config.seed` を使用) | 乱数シード。再現性のため数値をハードコードしてください。**任意の整数**を受け付けます。シードによって画像が変わります（サンプル参照） |
| `skip_animations` | `bool` | `False` | **変更は非推奨**: RTM は manim のスキップ経路を通りません。`animate` は通常どおり実行されます。測定結果では差がありません |

> **戻り値**: なし（インスタンスを構築します）。**むやみに**自分のシーンで `__init__` をオーバーライド**しないでください**: コンストラクタ引数（`random_seed` など）を渡す必要がある場合のみオーバーライドし、`super().__init__(...)` を呼び出してください。その他のセットアップは `setup()` に記述します。

#### サンプル: `Scene.__init__` コンストラクタ引数

5つの引数のうち直接目に見えるのは `random_seed` だけです。同じシーンでこの数値を1つ変えるだけで、5つの正方形の色の配置が変わります。`camera_class` / `always_update_mobjects` / `skip_animations` の現在値も画面に表示されます。

```python
import random

from real_time_manim import (
    Scene,
    Square, Text, VGroup,
    BLUE, RED, GREEN, YELLOW, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class CtorDemo(Scene):
    SEED = 1   #乱数シード: 7に変更して再度実行すると、5つの正方形の色順が変わります

    def __init__(self, **kwargs):
        super().__init__(random_seed=self.SEED, **kwargs)   # "random_seed" を Scene.__init__ に渡します

    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        info = VGroup(
            Text("random_seed=%d" % self.SEED, font_size=36, color=YELLOW),
            Text("camera_class=%s" % type(self.camera).__name__, font_size=28, color=WHITE),
            Text("always_update_mobjects=%s  skip_animations=%s" % (
                self.always_update_mobjects, self.skip_animations), font_size=22, color=GREEN),
        ).arrange(DOWN, buff=0.15).to_edge(UP)   #3行のラベル: 現在のコンストラクタ引数値を画面に表示
        order = [0, 1, 2, 3, 4]   # 0..4 のインデックスリストを準備
        random.shuffle(order)   #シャッフル; 結果は "random_seed" のみで決まります
        colors = [BLUE, RED, GREEN, YELLOW, WHITE]   #5色
        row = VGroup(*[Square(color=colors[i], side_length=0.9) for i in order])   #シャッフルされたインデックス順で正方形を作成
        row.arrange(RIGHT, buff=0.3).to_edge(DOWN)   #左から右へ一列に配置; 色順 = シャッフル順
        self.add(info, row)   #ラベルとこの正方形の列をシーンに追加
        win.play(FadeIn(row), run_time=0.5)   #列全体をフェードイン
        win.play(Wait(0.5))   #0.5秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: `__init__` をオーバーライドして `SEED` を `Scene.__init__` の `random_seed` に渡します。次に `construct` 内でそのシードによって決まる乱数列を使用して `[0, 1, 2, 3, 4]` をシャッフルし、シャッフルされた順序で5つの色付き正方形の列をフェードインします。画面上部には現在の `random_seed`、`camera_class`、その他の2つのブール引数が表示されます。

シーン全体に他の乱数源はないため、この列の色順は完全に単一の数値 `random_seed` によって決まります — 動画の前半は `SEED = 1`（緑、黄、白、青、赤）、後半は `SEED = 7`（白、青、黄、赤、緑）です。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-ctor.mp4" controls width="560"></video>

> 注意: `random.seed` / `np.random.seed` は `Scene.__init__` 内で既にシードされており、その後のコード内の任意の乱数呼び出しはそのシードを消費します。毎回まったく同じ結果を得るには `SEED` をハードコードしてください。
>
> 既定値は `camera_class=Camera` で、画面上に表示される `Camera` です。`MovingCamera` などの特殊カメラについては [MovingCamera](../Cameras/02-MovingCamera.md) を参照してください。

### Scene ライフサイクル: `Scene.setup` / `Scene.construct` / `Scene.tear_down`

```python
def setup(self) -> None:
def construct(self) -> None:
def tear_down(self) -> None:
```

| メソッド | 実行タイミング | RTM が呼ぶか? | 説明 |
| --- | --- | --- | --- |
| `setup()` | `construct()` の前 | はい | 引数なし、戻り値なし。共有オブジェクトの準備（正方形、プロット、カメラ設定）をここに書きます。`MovingCameraScene` や `ZoomedScene` などのサブクラスの初期化もここで行われます |
| `construct()` | `setup()` の後 | はい | 引数なし、戻り値なし。すべてのアニメーションコードをここに書きます。`add(...)` で画面に表示し、`win.play(...)` でアニメーションを再生し、`remove(...)` で取り除きます |
| `tear_down()` | シーンが終了するとき | はい | 引数なし、戻り値なし。manim は `Scene.render()` の最後に呼び出します。RTM はレコードライフサイクル（`real_time_manim/record.py` の `scene_lifecycle`）から try/finally 内で呼び出し、通常経路と例外経路の両方で**一度**実行されることを保証します。また、ファイルライターの二重クリーンアップを引き起こさずにフックのみを実行します（pytest `tests/test_gap_wait_timeline.py` で検証済み）。終了時のクリーンアップは `construct()` の末尾（`win.close()` の後でも）に置くこともできます |

#### サンプル: スクリプトの骨格 (setup → construct)

`setup` で準備した正方形が `construct` で描画されることで、`setup` が本当に先に実行されることが証明されます。`tear_down` の print はシーン終了時に表示されます。

```python
from real_time_manim import Scene, Square, Text, Create
from real_time_manim.vulkan_bind import MLWindow, Wait

class LifeDemo(Scene):
    def setup(self):
        self.square = Square(color=BLUE)   # setup は construct の前に実行されます。共有オブジェクトの準備に使用します

    def tear_down(self):
        print("tear_down ran")   #(RTM も 2026-10-16 以降これを呼び出します: レコードライフサイクルの try/finally が一度の実行を保証します)

    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("setup -> construct", font_size=40, color=YELLOW).to_edge(UP)   #画面上のタイトル
        self.add(title)   #タイトルをシーンに追加
        win.play(Create(self.square), run_time=0.8)   # setup() で準備した正方形を描画
        win.play(Wait(0.5))   #0.5秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: `setup()` は青い正方形を作成して `self.square` に保持します。`construct()` は RTM ウィンドウを開き、上部にタイトル行を配置し、その正方形を `Create` で描画し、最後に0.5秒待機して終了します。

正方形が描画できることは `setup()` が `construct()` より先に実行されることを証明します。`tear_down()` はシーン終了時に実行され、コンソールに `tear_down ran` と出力します — 一度実行して確認してください。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-life.mp4" controls width="560"></video>

> 注意: `MLWindow(960, 540)` は強制的に 1920×1080 に修正され、ヒント行が表示されます。これはエラーではなく、サイズを変更する必要はありません。
>
> 複数のシーンで共有する準備は `setup()` に置いてください — RTM はこのための専用ライフサイクル呼び出しを追加しており、`MovingCameraScene` のビューファインダー `self.camera.frame` は `setup()` 内で作成されます。

### `Scene.render`

```python
def render(self, preview: bool = False) -> bool:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `preview` | `bool` | `False` | `True` の場合、レンダリング後にファイルビューアを開きます |

戻り値は `bool`（`True` はシーンを再実行する必要があることを意味します）。

**RTM は `Scene.render` を経由しません**: レコードモジュール（`fast_record_scene` / `record_scene`）がシーンを `setup` → `construct` として直接駆動し、録画を引き受けるため、`render` 内の後処理（ファイルライターの `finish`、「ファイルビューアを開く」）は発生しません — `tear_down` は現在、レコードライフサイクルによって終了時に呼び出されます（前のセクション参照）。ビデオは生成されません。出力を得るには [録画メソッド](../../00-Getting-Started/03-Recording-Methods.md) の `fast_record_scene(...)` を使用してください。

### `Scene.camera` / `Scene.time`

```python
@property
def camera(self) -> Camera | OpenGLCamera: ...
@property
def time(self) -> float: ...
```

| 属性 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `self.camera` | `Camera \| OpenGLCamera` | `camera_class` のインスタンス | 直接読み取り可能な属性: 現在のシーンのカメラオブジェクト。パン/ズーム/ティルトはその状態を変更するだけです（例: `self.camera.frame`）。[カメラ](../Cameras/01-Camera.md) を参照 |
| `self.time` | `float` | 描画されたフレームに応じて累積 | **使用可能**: 描画された各フレームがそのフレームの `dt` を加算します（manim の `add_frame` セマンティクスに一致。描画されないフレームは何も追加しません）。「何秒再生されたか」を知るには直接読み取るか、自分で `run_time` を累積してください |

#### サンプル: `Scene.time` をフレームごとに読み取る

正方形が移動し、ラベルが毎フレーム更新される間に時間が経過します — `self.time` が描画フレームに応じて累積する直接的な証拠です。

```python
from real_time_manim import Scene, Square, Text, UP, DOWN, RIGHT, linear
from real_time_manim.vulkan_bind import MLWindow, Wait

class TimeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #RTMウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        sq = Square(color=GREEN).shift(DOWN)   #移動する正方形。時間が実際に経過することを証明します
        label = Text("scene.time = 0.00", font_size=40, color=YELLOW).to_edge(UP)   # self.time を表示するラベル

        def show_time(m):   #毎フレーム "self.time" をラベルに反映
            m.become(Text("scene.time = %.2f" % self.time, font_size=40, color=YELLOW).to_edge(UP))

        label.add_updater(show_time)   #mobject レベルのアップデータ: RTM が毎フレーム駆動します
        self.add(sq, label)   #正方形とラベルをシーンに追加
        win.play(sq.animate.shift(RIGHT * 4), run_time=0.8, rate_func=linear)   #正方形が右へ一定速度で移動
        win.play(Wait(0.4))   #0.4秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作: ラベルに mobject レベルのアップデータをアタッチし、毎フレーム `self.time` をテキストに更新します。その間、正方形は0.8秒間一定速度で右へ移動するため、時間が進み、ラベルも一緒に増加します。

`self.time` はレンダラーの累積クロックを読み取ります。Timeline が描画する各フレームは1フレーム分の `dt` を `renderer.time` に追加します（描画されないフレームはカウントされません）。これは manim の `add_frame` と同じセマンティクスです。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/01-Scene-Basics-time.mp4" controls width="560"></video>

> 注意: 「現在何秒目か」を知る必要がある場合は、`self.time` を直接読み取ってください（描画フレームごとに1回累積し、フレームが描画されないと進みません）。画面に表示するには、サンプルのようにアップデータで `Text` を更新するか、`ValueTracker` を使って時間を可視値に変換してください。
>
> `self.camera` は完全に使用可能です。通常のカメラオブジェクトであり、`frame` の変更や `set(width=...)` などの操作はすべて RTM に認識されます。
---

関連: [コンテンツの表示](02-Displaying-Content.md) · [再生と待機](03-Play-and-Wait.md) · [クイックスタート](../../00-Getting-Started/02-Quickstart.md) · [録画メソッド](../../00-Getting-Started/03-Recording-Methods.md)