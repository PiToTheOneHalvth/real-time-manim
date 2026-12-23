# Play と wait: play / wait ファミリー

アニメーション駆動の核心。RTM では常に再生を `win.play(...)` と書き、待機は `win.play(Wait(...))` と書くのが最適です。manim の形式 `self.wait` / `self.pause` / `self.wait_until` も動作しますが、最初に `self.play` を `win.play` に結線する必要があります。

## パラメータ

### `Scene.play`（RTM 形式：`win.play(...)`）

```python
def play(self, *args: Animation | Mobject | _AnimationBuilder, subcaption: str | None = None, subcaption_duration: float | None = None, subcaption_offset: float = 0, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*args` | `Animation \| Mobject \| _AnimationBuilder` | — | 再生するアニメーション。複数指定可能（**並列再生**、合計時間は最大の `run_time`）。`.animate...` ビルダーは自動的に解決される |
| `subcaption` | `str \| None` | `None` | 字幕テキスト：この play の字幕は「play 開始クロック + `subcaption_offset`」から記録される。録画終了時に同名の `.srt` が出力 mp4 の隣に自動的に書き出される（[字幕と音声](04-セクション-サブキャプション-サウンド.md) 参照） |
| `subcaption_duration` | `float \| None` | `None` | 字幕の表示時間（秒）。省略時はこの play の実際の時間 |
| `subcaption_offset` | `float` | `0` | 開始オフセット（秒）：字幕クロック = play 開始時刻 + このオフセット |
| `**kwargs` | `Any` | — | 認識されるのは2つのみ：`run_time=seconds`（この play 内の各アニメーションの時間を上書き）、`rate_func=function`（レート曲線を上書き）。他のキーワードは黙って無視されず警告が表示される |

> **戻り値**：なし。RTM ではウィンドウメソッドは `win.play(...)` です。シーンメソッドが内部的に `self.play` を呼び出す場合（例：`move_camera`、`Write` の内部再生）、最初に `self.play = win.play` と書いて結線してください。

#### サンプル: `win.play` の並列性 / run_time / rate_func / `.animate`

1つの `play` に2つのアニメーションを入れると並列になります。`rate_func=linear` は一定速度で、省略時のデフォルトはスムーズ（両端が遅く中央が速い）です。

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class PlayDemo(Scene):
    RUN_TIME = 0.6   #アニメーション時間：1.2に変更すると半分の速度になります

    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #"self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        a = Circle(color=RED).shift(LEFT * 2.5)   #左側の円
        b = Square(color=GREEN).shift(RIGHT * 2.5)   #右側の正方形
        self.add(a, b)   #両方のオブジェクトを画面に配置
        win.play(FadeIn(a), FadeIn(b), run_time=self.RUN_TIME)   #1つの play に複数のアニメーション = 並列再生
        win.play(a.animate.shift(RIGHT * 1.2), run_time=self.RUN_TIME, rate_func=linear)   #".animate" ビルダー + linear レート
        win.play(a.animate.shift(LEFT * 1.2), run_time=self.RUN_TIME)   #デフォルトのスムーズレート：両端が遅く中央が速い
        win.play(Write(Text("win.play", font_size=42, color=YELLOW).to_edge(DOWN)), run_time=self.RUN_TIME)   #Write 書き込みアニメーション
        win.play(Wait(0.4))   #0.4秒待機
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：最初に円と正方形を同時に `FadeIn` します（1つの `play` に2つのアニメーション = 並列、合計時間は `RUN_TIME`）。次に `.animate` を使って円を一定速度で右に動かし、デフォルトのスムーズレートで戻します—同じ変位でもレート曲線が異なります。最後に `Write` がテキスト行を書き、0.4秒待って終了します。

`RUN_TIME` を大きくすると、4つのアニメーションセグメントすべてが一緒に遅くなります。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-play.mp4" controls width="560"></video>

> 注意: `run_time` / `rate_func` はこの play の共通パラメータであり、**各**アニメーション自身の設定を上書きします。2つのアニメーションに異なる時間を与えるには、2つの `win.play` 呼び出しに分割してください。利用可能な `rate_func` 曲線については [レート関数](../../08-ユーティリティ/02-レート関数.md) を参照してください。

### 待機: `Wait` / `Scene.wait` / `Scene.pause` / `Scene.wait_until`

```python
#RTM の Wait（real_time_manim.vulkan_bind からインポート）。manim の Wait と同じ引数
class Wait(Animation):
    def __init__(self, run_time=1.0, rate_func=None, stop_condition=None, frozen_frame=None, **kwargs):
        ...

#manim の wait 形式（内部的にはすべて1つの再生になるため、最初に self.play = win.play を結線）
def wait(self, duration: float = DEFAULT_WAIT_TIME, stop_condition: Callable[[], bool] | None = None, frozen_frame: bool | None = None) -> None:
    ...
def pause(self, duration: float = DEFAULT_WAIT_TIME) -> None:
    ...
def wait_until(self, stop_condition: Callable[[], bool], max_time: float = 60) -> None:
    ...
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `duration` / `run_time` | `float` | `DEFAULT_WAIT_TIME` (=1.0) | 待機時間（秒）。0より大きい必要があり、0や負の値を書くと manim と同様に直接 `ValueError` が発生します（`validate_run_time` 参照）。`win.play(Wait(0.5))`（RTM の `Wait`）を推奨。`self.wait(0.5)` も同等です |
| `stop_condition` | `Callable[[], bool] \| None` | `None` | 毎フレーム評価されます：条件関数は各フレームの描画後に1回呼び出され、真なら待機が早期終了します（manim と同じチェックタイミング）。注意: 順方向再生（`play` / `wait`）中のみ有効で、ランダムアクセスフレーム抽出（`FrameServer`）では全時間レンダリングされます。条件関数が例外を発生させた場合、再生全体をクラッシュさせずに待機が正常終了します。`frozen_frame=True` とは排他であり、両方を渡すと `ValueError` が発生します（manim と同じエラー） |
| `frozen_frame` | `bool \| None` | `None` | 待機中の画面が「フリーズ」か「ステップ実行」かを制御します：`True` = 待機中はアップデータが一切駆動されず画面がフリーズ（`self.pause` はまさにこれ）。`False` = シーン内のアップデータがフレームごとに駆動され続ける。`None`（デフォルト）は自動判定 — アップデータ、シーンレベルの更新関数、`stop_condition` がない場合はフリーズ、それ以外はステップ実行。manim と同じルール |
| `max_time` | `float` | `60` | `wait_until` のみ：待機時間の上限。`stop_condition` が早期に真になれば、この値より短く停止します |

#### サンプル: 4つの待機方法

`win.play(Wait(...))`、`self.wait`、`self.pause` は同じ動作です（フリーズ画像、正確な時間）。`self.wait_until` の条件は毎フレーム評価され、真になり次第早期終了します — `lambda: True` は最初のフレーム後に真なので、待機は1フレームだけ余分にレンダリングされます。

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class WaitDemo(Scene):
    FLAVOR = "play_wait"   #待機形式：4種類。下のサブクラスを参照

    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #"self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   #self.wait / self.pause / self.wait_until は内部で self.play を呼ぶため、最初に結線
        tag = Text(self.FLAVOR, font_size=40, color=YELLOW).to_edge(UP)   #現在の形式を画面上部に表示
        sq = Square(color=BLUE).shift(DOWN)   #静止した正方形。待機中に画面が本当に動かないことを明確にする
        self.add(tag, sq)   #ラベルと正方形をシーンに追加
        win.play(FadeIn(sq), run_time=0.3)   #最初に0.3秒でフェードイン
        if self.FLAVOR == "play_wait":
            win.play(Wait(0.5))   #RTM形式：win.play(Wait(秒数))
        elif self.FLAVOR == "self_wait":
            self.wait(0.5)   #manim形式：self.play経由で転送され、0.5秒待機
        elif self.FLAVOR == "self_pause":
            self.pause(0.3)   #画面をフリーズするポーズ、0.3秒待機
        else:
            self.wait_until(lambda: True, max_time=0.3)   #条件付き待機。条件は最初のフレーム後に真なので、待機は即終了
        win.close()   #RTMウィンドウを閉じる






```

このコードの動作：画面上部に使用中の待機形式が表示され、正方形が0.3秒でフェードインし、その後 `FLAVOR` によって4つの待機のうち1つが選択され、その間画面は完全にフリーズします。

4つのビデオセグメントは順に：

- `win.play(Wait(0.5))` (48フレーム = 18フレームのフェードイン + 30フレームの待機)
- `self.wait(0.5)` (48フレーム)
- `self.pause(0.3)` (36フレーム)
- `self.wait_until(lambda: True, max_time=0.3)` (19フレーム = 18フレームのフェードイン + 1フレームの待機)

最後のセグメントの条件は毎フレーム評価され、最初のフレーム後に真になるため、`max_time` の大部分が残っている間に待機が終了します—これこそが「ある条件まで待つ」という使い方です。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-wait.mp4" controls width="560"></video>

> 注意: 3つの落とし穴。
>
> - ① `self.wait` / `self.pause` / `self.wait_until` はすべて内部で `self.play` を呼び出します。`self.play = win.play` を忘れると、それらは manim 自身のレンダリング経路を使用し、RTM ウィンドウに画面が表示されません。
> - ② 待機ファミリーのうち `win.play(Wait(...))` だけが RTM の `Wait` を使用します。`self.wait` やその仲間は manim の `Wait` を使用し、それが空の `Mobject` を抱えて毎回 `scene.mobjects` に空オブジェクトを1つ追加します（画面には影響しませんが、`len(self.mobjects)` のカウントが増えます）。
> - ③ `stop_condition` は順方向再生中にのみフレームごとに評価されます。ランダムアクセスフレーム抽出（`FrameServer` / `render_at`）では全時間レンダリングされるため、ランダムアクセス安全なイベント同期として使用しないでください。

### `Scene.add_updater` / `Scene.remove_updater`

```python
def add_updater(self, func: Callable[[float], None]) -> None:
def remove_updater(self, func: Callable[[float], None]) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `func` | `Callable[[float], None]` | — | 毎フレーム、フレーム間隔 `dt` を引数に呼び出されるシーンレベルの更新関数。すべての mobject レベルアップデータが実行された後に実行されます（manim と同じ順序）。`remove_updater` はリストから取り除き、直後に実行を停止します |

Mobject レベルアップデータ（`mobject.add_updater`）も毎フレーム駆動されます。[アップデータ](../../02-Mobject/08-Updaters-Mobject-のメソッド.md) を参照。2つの形式は混在可能です。

#### サンプル: シーンレベル vs mobject レベルアップデータ

同じ `wait` の中で、青い正方形（mobject レベルアップデータ）と赤い正方形（シーンレベルアップデータ）がそれぞれのラベルと一緒に上に動きます。両方のアップデータを削除すると、2回目の `wait` では正方形もラベルも停止します。

```python
from real_time_manim import (
    Scene,
    Square, Circle, Text,
    BLUE, RED, GREEN, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, Write, linear,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UpdaterDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   #RTMウィンドウを作成
        win.scene = self   #"self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        self.play = win.play   #シーンメソッドが内部で self.play を呼ぶため、最初に結線
        mob = Square(color=BLUE).shift(LEFT * 3 + DOWN * 2)   #mobject レベルアップデータで駆動される正方形
        via_scene = Square(color=RED).shift(RIGHT * 3 + DOWN * 2)   #シーンレベルアップデータで駆動される正方形
        lbl1 = Text("mobject.add_updater", font_size=24, color=BLUE).next_to(mob, UP, buff=0.35)   #put both squares on screen
        lbl2 = Text("scene.add_updater", font_size=24, color=RED).next_to(via_scene, UP, buff=0.35)   #label on the left
        self.add(mob, via_scene, lbl1, lbl2)   #label on the right
        mob.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #mobject level: moves up 1.8 units per second by time (frame-rate independent)
        lbl1.add_updater(lambda m, dt: m.shift(UP * 1.8 * dt))   #caption follows the square so it isn't covered

        def scene_updater(dt):   #シーンレベル：RTMが毎フレーム駆動
            via_scene.shift(UP * 1.8 * dt)
            lbl2.shift(UP * 1.8 * dt)   #caption moves with the square

        self.add_updater(scene_updater)   #関数をシーンに登録
        win.play(Wait(0.5))   #0.5秒待機：青い正方形とそのラベルが上に動き、赤い正方形とそのラベルも動く
        self.remove_updater(scene_updater)   #remove the scene-level updater (the red square and right caption stop together)
        mob.clear_updaters()   #remove the mobject-level updater, the blue square stops
        lbl1.clear_updaters()   #also remove the left caption's updater so it does not keep drifting after its square stops
        win.play(Wait(0.5))   #wait another 0.5s: neither square nor caption moves
        win.close()   #RTMウィンドウを閉じる
```

このコードの動作：左右に1つずつ正方形を配置します。左側は mobject レベルアップデータ（`shift(UP * 1.8 * dt)`、1秒あたり1.8単位）を持ち、右側は同じロジックを `self.add_updater` でシーンに登録します。

最初の0.5秒の待機中、2つの正方形とそれぞれのラベルは同期して0.9単位上に動きます — 速度に `dt` が掛かっているのでフレームレートに依存しません。両方のアップデータ種類が RTM によって毎フレーム駆動され、シーンレベルのものは mobject レベルの後に実行されます（manim と一致）。シーンレベルアップデータ、正方形のアップデータ、左ラベルのアップデータを削除すると、2回目の待機では2つの正方形も2つのラベルも静止します — 正方形が止まった後に左ラベルが上に流れ続けることはありません。

<video src="../../../en_US/01-Scenes-and-Cameras/Scenes/assets/RTM output/03-Play-and-Wait-updater.mp4" controls width="560"></video>

> 注意: mobject レベルアップデータの関数シグネチャは自由です：`func()`、`func(m)`、`func(m, dt)` すべて動作します（引数の数でディスパッチされます）。`VGroup` にネストされた子も1つずつ駆動されます。
>
> シーンレベルアップデータは常に1つの `dt` 引数を取り、アップデータ内で他のオブジェクトを変更しても問題ありません。

### `Scene.validate_run_time`

```python
@classmethod
def validate_run_time(cls, run_time: float, method: Callable[[Any], Any], parameter_name: str = "run_time") -> float:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `run_time` | `float` | — | 検証する時間（秒）。正でなければならず、そうでなければ `ValueError` が発生します |
| `method` | `Callable` | — | エラーメッセージに表示されるメソッド（例：`self.play`） |
| `parameter_name` | `str` | `"run_time"` | エラーメッセージに表示される引数名 |

検証済みの `float` を返します（1フレームより短い場合は警告され、1フレームにクランプされます）。

`win.play` は現在これ**を呼び出します**：`run_time` を0または負の値にすると直接 `ValueError` が発生し（manim の親切なエラー）、1フレームより短い場合は警告されて1フレームにクランプされます。`wait` / `wait_until` も `play` を経由するため同様に保護されます。時間を検証する必要がある独自のアニメーションクラスを作成する際には手動で呼び出すこともできます。動画はありません。

---

関連: [シーンの基本](01-シーンの基本.md) · [字幕と音声](04-セクション-サブキャプション-サウンド.md) · [play と wait のパラメータ](../../03-アニメーション/共通/02-Scene.play-wait-pause-wait_until-の引数.md) · [アップデータ](../../02-Mobject/08-Updaters-Mobject-のメソッド.md) · [録画方法](../../00-はじめに/03-録画メソッド.md)
