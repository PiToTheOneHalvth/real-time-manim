# ThreeDScene（3Dシーン）

3Dビュー制御シーンです。`Scene` を `ThreeDCamera` に置き換え、ビュー（`phi` / `theta` / `gamma`）、ズーム（`zoom`）、フレーム中心をいつでも変更でき、さらにアンビエント回転、3D錯視の揺れ、オブジェクトを画面に固定する固定ファミリー、そして拡張サブクラス `SpecialThreeDScene` を備えています。角度は常に**ラジアン**です（`70 * DEGREES` は70°です）。

RTM環境ではこれらすべてがレンダリングされ、動作が検証されています。ただし、「ビュー」のコンストラクタ引数は単に保存されるだけで、それ自体では効果がありません（サンプル1参照）。

## 引数

### class ThreeDScene

```python
def __init__(self, camera_class: type[ThreeDCamera] = ThreeDCamera, ambient_camera_rotation: dict | None = None, default_angled_camera_orientation_kwargs: dict | None = None, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `camera_class` | `type[ThreeDCamera]` | `ThreeDCamera` | カメラクラス。**渡せるもの**: `ThreeDCamera`（デフォルト）。**非推奨**: これを置き換えること — 以下の `phi`/`theta`/`gamma`/`zoom` はすべて `ThreeDCamera` のプロパティに依存しているため |
| `ambient_camera_rotation` | `dict \| None` | `None` | **保存されるが未使用**: `{"theta": 0.15}` のような形。アップストリームでは `self.ambient_camera_rotation` に格納するだけで、ライブラリ全体のどこにも読み出されず、テストでもフレームは動きません。回転させるには `construct` 内で `begin_ambient_camera_rotation()` を呼び出してください（サンプル3） |
| `default_angled_camera_orientation_kwargs` | `dict \| None` | `{"phi": 70*DEGREES, "theta": -135*DEGREES}` | **保存されるが、後でのみ使用**: 同様にまず保存され、`set_to_default_angled_camera_orientation()` が呼び出されたときのみ読み出されて適用されます（サンプル1）。角度を直接設定するには `set_camera_orientation` を使用してください |
| `**kwargs` | `Any` | — | `Scene.__init__` に転送されます（`random_seed` など。詳細は [シーンの基本](../シーン/01-シーンの基本.md) 参照） |

> **戻り値**: なし（インスタンスを構築します）。

関連メソッド（`default_angled_camera_orientation_kwargs` を読み出す唯一の場所）:

```python
def set_to_default_angled_camera_orientation(self, **kwargs: Any) -> None:
```

保存されている角度付きビューの辞書（`kwargs` でその場で上書き可能、例: `set_to_default_angled_camera_orientation(phi=60 * DEGREES)`）を `set_camera_orientation` に渡します。**戻り値**: なし。

#### サンプル: コンストラクタ引数の変更

何も渡さない場合、開始ビューは実際には**正面**です（`phi=0°`、`theta=0°`。古典的な斜め角度は自動的には現れません）。両方のビューコンストラクタ引数は保存されますが未使用です — `default_angled_camera_orientation_kwargs` は `set_to_default_angled_camera_orientation()` が呼ばれるまで待機し、`ambient_camera_rotation` はアップストリームで誰も読み出しません。

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, FadeIn, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # アニメーション時間を消費せずに上部キャプションのテキストを即座に切り替える
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class CtorDefault(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # このmanimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # シーンメソッドは内部で self.play を呼ぶため、先にウィンドウに接続する
        axes = ThreeDAxes()   # デフォルトの3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("", font_size=30, color=YELLOW)   # 上部キャプションテキスト（後で内容を切り替える）
        self.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定し、ビューがどう回っても視聴者に向くようにする
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(axes, cube, cap)   # 軸、立方体、タイトルをシーンに追加
        say(cap, "default phi=0° theta=0°")   # 何も渡さない: 開始は正面ビュー
        win.play(FadeIn(cube), run_time=0.5)   # 立方体をフェードイン
        win.play(Wait(1.4))   # 1.4秒待機してデフォルトビューを確認
        self.set_to_default_angled_camera_orientation()   # 保存されたデフォルト斜めビュー {phi:70°, theta:-135°} を適用
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # manimの古典的な斜めビューにジャンプ
        win.close()   # RTMウィンドウを閉じる


class CtorAngled(ThreeDScene):
    def __init__(self, **kwargs):
        # コンストラクタ引数は self.default_angled_camera_orientation_kwargs に保存されるだけで、それ自体では誰も使用しない
        super().__init__(
            default_angled_camera_orientation_kwargs=
            {"phi": 60 * DEGREES, "theta": -45 * DEGREES}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # このmanimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # シーンメソッドは内部で self.play を呼ぶため、先にウィンドウに接続する
        axes = ThreeDAxes()   # デフォルトの3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("", font_size=30, color=YELLOW)   # 上部キャプションテキスト（後で内容を切り替える）
        self.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(axes, cube, cap)   # 軸、立方体、タイトルをシーンに追加
        say(cap, "ctor kwarg stored ... view unchanged")   # コンストラクタ引数を渡したが、誰も読み出さない
        win.play(FadeIn(cube), run_time=0.5)   # 立方体をフェードイン
        win.play(Wait(1.4))   # まだ正面ビュー: 引数を渡すだけでは効果がない
        self.set_to_default_angled_camera_orientation()   # このメソッドを呼んで初めて読み出されて適用される
        say(cap, "set_to_default_angled_camera_orientation()")
        win.play(Wait(1.6))   # 今回はカスタムの phi=60° theta=-45° にジャンプ
        win.close()   # RTMウィンドウを閉じる


class CtorAmbient(ThreeDScene):
    def __init__(self, **kwargs):
        # このコンストラクタ引数も同様に self.ambient_camera_rotation に保存されるだけで、ライブラリの誰も読み出さない（アップストリームがそうなっている）
        super().__init__(ambient_camera_rotation={"theta": 0.15}, **kwargs)

    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # このmanimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # シーンメソッドは内部で self.play を呼ぶため、先にウィンドウに接続する
        axes = ThreeDAxes()   # デフォルトの3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("", font_size=30, color=YELLOW)   # 上部キャプションテキスト（後で内容を切り替える）
        self.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(axes, cube, cap)   # 軸、立方体、タイトルをシーンに追加
        self.set_camera_orientation(phi=65 * DEGREES, theta=-90 * DEGREES)   # 回転するか分かるように、まず斜めビューを設定
        say(cap, "ambient_camera_rotation ... no effect")
        win.play(FadeIn(cube), run_time=0.5)   # 立方体をフェードイン
        win.play(Wait(1.5))   # フレームは動かない: 誰もこの引数を読まない
        self.begin_ambient_camera_rotation(rate=0.15)   # アンビエント回転はメソッド経由でのみ機能する
        say(cap, "begin_ambient_camera_rotation(rate=0.15)")
        win.play(Wait(1.5))   # これで回転し始める
        self.stop_ambient_camera_rotation()   # 停止
        win.play(Wait(0.3))   # 0.3秒待機して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 3つのクリップが連続し、すべてコンストラクタ引数に関するものです。

- 1つ目は何も渡さず、正面から始まり、`set_to_default_angled_camera_orientation()` を呼んで保存されている古典的な斜めビュー（70° / -135°）にジャンプします。
- 2つ目は構築時にカスタムの `{phi: 60°, theta: -45°}` を渡しますが、フレームは**依然として動きません**（引数単独では未使用）。同じメソッドが呼ばれるとカスタム角度にジャンプします。
- 3つ目は `ambient_camera_rotation={"theta": 0.15}` を渡しますがフレームは動かず、その後 `begin_ambient_camera_rotation()` を呼ぶと回転し始めます — 両方の引数が「保存されるが未使用」であることを証明する制御です。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-ctor.mp4" controls width="560"></video>

> 注意: コンストラクタ引数が効果を持たないのはアップストリーム `manim` 0.21 の既存の動作です。コマンドラインレンダリングとRTMはまったく同じであり、RTMの問題ではありません。
>
> 日常的には、斜めビューを設定する最も直接的な方法は `construct` 内で `set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES)` を使用することです。`default_angled_camera_orientation_kwargs` の目的は「1ステッププリセットしていつでもそこに戻れる」ことです。
>
> `ambient_camera_rotation` 引数は完全に無視して構いません。アンビエント回転の正しい方法はサンプル3の `begin_ambient_camera_rotation()` です。

### set_camera_orientation / move_camera

`set_camera_orientation` はビューを**即座に**設定します（アニメーションなし、1フレームのジャンプ）。`move_camera` は**アニメーション付きで**移動します（内部で `self.play(...)` を呼ぶため、RTM環境では事前に `self.play = win.play` を設定する必要があります）。両方の引数の意味は同じで、`None` として渡された引数は変更されません。

```python
def set_camera_orientation(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, **kwargs: Any) -> None:
def move_camera(self, phi: float | None = None, theta: float | None = None, gamma: float | None = None, zoom: float | None = None, focal_distance: float | None = None, frame_center: Mobject | Sequence[float] | None = None, added_anims: Iterable[Animation] = [], **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `phi` | `float \| None` | `None`（変更なし） | 極角（ラジアン）: `0` = 正面から真下、`70 * DEGREES` ≈ 古典的な斜めビュー。**受け付けるもの**: 任意のラジアン値 |
| `theta` | `float \| None` | `None`（変更なし） | 方位角（ラジアン）: 垂直軸周りの回転量。古典的な値は `-135 * DEGREES` |
| `gamma` | `float \| None` | `None`（変更なし） | ロール角（ラジアン）: フレームがビュー軸周りに「首をかしげる」。大きくしすぎるとテキストが上下逆になるため**非推奨** |
| `zoom` | `float \| None` | `None`（変更なし、つまり `1.0`） | ズーム倍率: `>1` で拡大、`<1` で縮小。**受け付けるもの**: 一般的に `0.5` ～ `3`。大きすぎると黒だけが残ります |
| `focal_distance` | `float \| None` | `None`（変更なし） | 焦点距離（遠近感の強さ）。通常は空のままにし、`zoom` と一緒に調整する場合のみ使用 |
| `frame_center` | `Mobject \| Sequence[float] \| None` | `None`（フレーム中心） | フレーム中心を特定のオブジェクトまたは座標に移動します。**受け付けるもの**: mobject または `[x, y, z]` |
| `added_anims` | `Iterable[Animation]` | `[]` | `move_camera` のみ: カメラの動きと**同時に**再生する他のアニメーション |
| `**kwargs` | `Any` | — | `move_camera` のみ: `self.play` に転送されます（例: `run_time=1.2`）。`set_camera_orientation` にはアニメーションがないため、渡しても何も起こりません |

> **戻り値**: なし。

#### サンプル: `set_camera_orientation` / `move_camera` の変更

`set_camera_orientation` は1ステップで到達し、`move_camera` は滑らかに移動します。1つのサンプルで5つのエントリポイント — `phi`/`theta` → `gamma` → `zoom` → `frame_center` — を順に試し、最後にすべてリセットします。

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, ORIGIN, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # アニメーション時間を消費せずに上部キャプションのテキストを即座に切り替える
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class OrientationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # このmanimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # move_camera は内部で self.play を呼ぶため、先にウィンドウに接続する
        axes = ThreeDAxes()   # デフォルトの3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("", font_size=30, color=YELLOW)   # 上部キャプションテキスト（後で内容を切り替える）
        self.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(axes, cube, cap)   # 3つのオブジェクトをシーンに追加

        say(cap, "set_camera_orientation phi=30° theta=-60°")
        self.set_camera_orientation(phi=30 * DEGREES, theta=-60 * DEGREES)   # 新しいビューに即座にジャンプ、アニメーションなし
        win.play(Wait(0.8))   # 0.8秒待機して結果を確認

        say(cap, "move_camera phi=70° theta=-45°")
        self.move_camera(phi=70 * DEGREES, theta=-45 * DEGREES, run_time=1.2)   # 新しい phi/theta への軌道移動をアニメーション化
        win.play(Wait(0.3))   # 0.3秒待機

        say(cap, "move_camera gamma=25°")
        self.move_camera(gamma=25 * DEGREES, run_time=0.8)   # ビュー軸周りにフレームを25°ロール
        win.play(Wait(0.3))   # 0.3秒待機

        say(cap, "move_camera zoom=1.8")
        self.move_camera(zoom=1.8, run_time=0.8)   # 1.8倍にズームイン
        win.play(Wait(0.3))   # 0.3秒待機

        say(cap, "move_camera frame_center=cube")
        self.move_camera(frame_center=cube, run_time=0.8)   # フレーム中心を立方体に移動
        win.play(Wait(0.6))   # 0.6秒待機

        say(cap, "set_camera_orientation reset all")
        self.set_camera_orientation(phi=70 * DEGREES, theta=-135 * DEGREES,   # phi/theta/gamma/zoom を1ステップでリセット
                                    gamma=0, zoom=1, frame_center=ORIGIN)
        win.play(Wait(0.5))   # 0.5秒待機して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まず `set_camera_orientation` で `phi=30°` のトップダウンビューに1フレームでジャンプし、次に `move_camera` で `70°/-45°` へ滑らかに移動します。その後、同じ `move_camera` で3つの「ローカル」な引数を順に示します: `gamma` はフレームを25°ロールさせ、`zoom=1.8` でズームインし、`frame_center=cube` でフレーム中心を立方体に移動します（最初の2つは中心を動かさず、これはズームを変えません）。

最後に1つの `set_camera_orientation` で `phi`/`theta`/`gamma`/`zoom`/`frame_center` をすべて同時にリセットし、カメラは古典的な斜めのフルビューに戻ります。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-camera.mp4" controls width="560"></video>

> 注意: `set_camera_orientation` にはアニメーションがありません（1フレームのジャンプ）。滑らかな遷移には `move_camera` を使用してください。`move_camera` は内部で `self.play` を呼ぶため、RTM環境では最初に `self.play = win.play` と書く必要があります。そうしないとカメラは動きません。角度はすべてラジアンなので、`25 * DEGREES` は25°です。
>
> リセット時には `frame_center=ORIGIN` を忘れないでください — `phi/theta` だけでは、以前動かしたフレーム中心はその場所に残ります。
>
> また、`zoom` **コンストラクタ引数**は常に機能していましたが、ランタイムの `move_camera(zoom=…)` / `set_zoom` はRTMで2026-10-17に初めて実際に効果を持つようになりました（それ以前は `camera_state` が `camera.zoom` を読み取っていましたが、これは `ThreeDCamera` の書き込み一回きりの死んだ属性で、アニメーションは `zoom_tracker` / `get_zoom` を駆動していました）。したがって、このクリップの `zoom=1.8` のズームインは当時は効果がありませんでした。このエントリは修正後に有効です。

### begin/stop_ambient_camera_rotation, begin/stop_3dillusion_camera_rotation

アンビエント回転は軸を中心に一定速度で回転します（負の値は逆回転）。回転は「再生中」にのみ進行するため、`Wait` と組み合わせることでおなじみの周回遷移が得られます。3D錯視回転は現在のビューの周りをわずかに揺らして奥行き感を生み出します。

```python
def begin_ambient_camera_rotation(self, rate: float = 0.02, about: str = "theta") -> None:
def stop_ambient_camera_rotation(self, about: str = "theta") -> None:
def begin_3dillusion_camera_rotation(self, rate: float = 1, origin_phi: float | None = None, origin_theta: float | None = None) -> None:
def stop_3dillusion_camera_rotation(self) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `rate` | `float` | `0.02`（錯視回転では `1`） | 毎秒回転するラジアン数 / 揺れの速さ。**受け付けるもの**: 任意の実数。サンプルでは `0.15`, `0.2` を使用。負の値は逆回転 |
| `about` | `str` | `"theta"` | どの軸を中心に回転するか: `"theta"`（垂直軸周りの周回）、`"phi"`（ピッチ）、`"gamma"`（ロール）のいずれか |
| `origin_phi` | `float \| None` | `None`（現在値を採用） | 錯視が揺れる中心の極角。通常は空のまま |
| `origin_theta` | `float \| None` | `None`（現在値を採用） | 錯視が揺れる中心の方位角。通常は空のまま |

> **戻り値**: なし（`stop_*` の `about` は `begin_*` と対になる必要があります）。

#### サンプル: アンビエント回転 / 3D錯視の変更

アンビエント回転は軸を中心に一定速度で回転し、回転中はフレームが「再生中」である必要があります（RTMでは `win.play(Wait(...))` の間）。3D錯視は現在のビューの周りをわずかに揺らします。

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

def say(cap, text):   # アニメーション時間を消費せずに上部キャプションのテキストを即座に切り替える
    cap.become(Text(text, font_size=30, color=YELLOW).to_edge(UP))

class RotationDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # このmanimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # シーンメソッドは内部で self.play を呼ぶため、先にウィンドウに接続する
        axes = ThreeDAxes()   # デフォルトの3D軸
        cube = Cube(side_length=1.5).set_color(BLUE)   # 参照用の青い立方体
        cap = Text("", font_size=30, color=YELLOW)   # 上部キャプションテキスト（後で内容を切り替える）
        self.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(axes, cube, cap)   # 3つのオブジェクトをシーンに追加
        self.set_camera_orientation(phi=60 * DEGREES, theta=-90 * DEGREES)   # まず斜めビューを設定

        say(cap, "ambient rate=0.15 about=theta")
        self.begin_ambient_camera_rotation(rate=0.15, about="theta")   # 垂直軸周りに毎秒0.15ラジアンで一定回転
        win.play(Wait(1.6))   # 回転中も待機し続けることで、フレームが回転し続ける
        self.stop_ambient_camera_rotation()   # 停止（about は begin に渡したものと一致させる）

        say(cap, "ambient rate=0.2 about=phi")
        self.begin_ambient_camera_rotation(rate=0.2, about="phi")   # 極角方向の回転に切り替え
        win.play(Wait(1.6))   # 回転中も待機し続ける
        self.stop_ambient_camera_rotation(about="phi")   # 停止

        say(cap, "3dillusion rate=1")
        self.begin_3dillusion_camera_rotation(rate=1)   # 現在のビュー周りにわずかに揺らして奥行き感を出す
        win.play(Wait(1.6))   # 揺れている間も待機し続ける
        self.stop_3dillusion_camera_rotation()   # 停止
        win.play(Wait(0.3))   # 0.3秒待機して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まずカメラを斜めビューに設定し、次に3つの回転セグメントを開始します。1つ目は垂直軸周りに（`about="theta"`）1.6秒間一定回転して停止します。2つ目は `about="phi"` に切り替えてピッチ方向にさらに1.6秒間回転し、`stop` には同じ `about` を渡します。3つ目は3D錯視回転（`rate=1`）を開始し、フレームが現在のビューの周りをわずかに揺れて奥行き感を与え、最後に停止して終了します。

全体を通して、上部のタイトルは画面に固定されているため常に視聴者を向いています。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-rotation.mp4" controls width="560"></video>

> 注意: `stop_*` の `about` は `begin_*` に渡したものと一致させる必要があります（`theta` と `phi` はそれぞれ自分自身を停止します。間違ったものを渡すと停止しません）。
>
> 回転は「再生中」にのみ進行します。RTMでは `win.play(Wait(1.6))` のような待機中に回転します — 再生ループに入らない形式に切り替えないでください。コンストラクタ引数 `ambient_camera_rotation` にはこの効果はありません（サンプル1参照）。回転させるにはメソッドを呼び出す必要があります。

### add/remove_fixed_in_frame_mobjects, add/remove_fixed_orientation_mobjects

`add_fixed_in_frame_mobjects` はオブジェクトを画面に「固定」します（位置と向きの両方がロックされ、カメラがどう回っても動きません — 3Dシーンでのタイトルや数式に適しています）。`add_fixed_orientation_mobjects` は**向き**のみをロックします（テキストは常にカメラを向きますが、位置は3D空間にあり、カメラの遠近感に合わせてパンします）。`remove_*` は対応するロックを解除します。

```python
def add_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def remove_fixed_in_frame_mobjects(self, *mobjects: Mobject) -> None:
def add_fixed_orientation_mobjects(self, *mobjects: Mobject, **kwargs: Any) -> None:
def remove_fixed_orientation_mobjects(self, *mobjects: Mobject) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*mobjects` | `Mobject` | — | 固定（または解除）するオブジェクト。一度に複数渡せます |
| `**kwargs` | `Any` | — | `add_fixed_orientation_mobjects` のみ: `use_static_center_func: bool`, `center_func: Callable`。向きロックの中心点アルゴリズムを制御します。通常は空のまま |

> **戻り値**: なし。

#### サンプル: `add_fixed_in_frame_mobjects` の変更

同じシーンに2つのオブジェクト: タイトルは `fixed_in_frame`（位置と向きの両方をロック）、ラベルは `fixed_orientation`（向きのみ）。一周回った後に両方のロックを解除し、すぐに通常の3Dオブジェクトに戻ります。

```python
from real_time_manim import ThreeDScene, ThreeDAxes, Cube, Text, \
    BLUE, GREEN, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

class FixedDemo(ThreeDScene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # このmanimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # move_camera は内部で self.play を呼ぶため、先にウィンドウに接続する
        axes = ThreeDAxes()   # デフォルトの3D軸
        cube = Cube(side_length=1.2).set_color(BLUE)   # 参照用の青い立方体
        title = Text("fixed_in_frame", font_size=34, color=YELLOW)   # 画面固定を示すタイトル
        tag = Text("fixed_orientation", font_size=26, color=GREEN)   # 向きロックを示すラベル
        tag.next_to(cube, UP)   # 3D空間で立方体の上にラベルを配置
        self.add_fixed_in_frame_mobjects(title)   # タイトル: 位置と向きの両方を画面にロック
        title.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add_fixed_orientation_mobjects(tag)   # ラベル: 向きのみロック、位置は3D空間のまま
        self.add(axes, cube, tag)   # 軸、立方体、ラベルをシーンに追加（タイトルは既に固定済み）
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)   # 斜めビューを設定
        win.play(Wait(0.8))   # 0.8秒待機して2つのオブジェクトの位置を確認

        self.move_camera(theta=-140 * DEGREES, run_time=1.6)   # 90°周回: タイトルは動かず、ラベルは立方体とともにフレーム内で移動
        win.play(Wait(0.4))   # 0.4秒待機

        self.remove_fixed_in_frame_mobjects(title)   # 画面固定を解除
        self.remove_fixed_orientation_mobjects(tag)   # 向きロックを解除
        self.move_camera(theta=-190 * DEGREES, run_time=1.4)   # もう一度周回: 両方のオブジェクトが通常の3Dオブジェクトになり、ビューとともに傾く
        win.play(Wait(0.4))   # 0.4秒待機して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まず斜めビューを設定して2つのオブジェクトの初期状態を確認します — 黄色いタイトルは画面上部に固定され、緑のラベルは3D空間で立方体の上にぶら下がっています。

最初の `move_camera` で90°周回します: タイトルは動かず（固定されているため）、ラベルは立方体とともにフレーム内で位置が移動します（位置はまだ3D空間にあるため）。その後、両方のロックを解除し、2回目の周回では両方とも通常の3Dオブジェクトとなり、ビューとともに傾き、一緒に背面へ回り込みます。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-fixed.mp4" controls width="560"></video>

> 注意: `add_fixed_in_frame_mobjects` はオブジェクトを**直接シーンに追加**するため、再度 `self.add(...)` する必要はありません（サンプルでタイトルが `self.add` の引数に含まれていないのはそのためです）。`remove_*` はロックを解除するだけで、オブジェクトはシーンに残ります。
>
> 「常にカメラを向くが、遠近感によって押し流される」テキスト（オブジェクトに貼り付けたラベルなど）には `fixed_orientation` を使用し、完全に静止したもの（タイトル、キャプション）には `fixed_in_frame` を使用してください。

### class SpecialThreeDScene

拡張された `ThreeDScene` です。シェーディングと指数投影がデフォルトで有効になり、3D軸セットと球に対する独自のデフォルトパラメータを持ちます。

関連メソッド: `get_axes()` は3D軸を構築し、`get_sphere(**kwargs)` は球を構築し、`get_default_camera_position()` はデフォルトビューの辞書を返し、`set_camera_to_default_position()` はカメラをデフォルトの斜めビューに戻します。

> アップストリーム `manim` 0.21 ではこのサブクラスに**3つのバグ**があります（構築中に `self.renderer` を読み出す、デフォルトの `three_d_axes_config` に削除された `tick_frequency` が含まれる、`get_axes` が削除された `axis.tick_marks` を使用する）。そのまま継承するとコマンドラインレンダリングでもクラッシュします。
>
> サンプルでは3つの回避策を示しています。それをコピーすればレンダリングが動作します。

```python
def __init__(self, cut_axes_at_radius: bool = True, camera_config: dict = {"should_apply_shading": True, "exponential_projection": True}, three_d_axes_config: dict = {...}, sphere_config: dict = {"radius": 2, "resolution": (24, 48)}, default_angled_camera_position: dict = {"phi": 70 * DEGREES, "theta": -110 * DEGREES}, low_quality_config: dict = {...}, **kwargs: Any) -> None:
def get_axes(self) -> ThreeDAxes:
def get_sphere(self, **kwargs: Any) -> Surface:
def get_default_camera_position(self) -> dict:
def set_camera_to_default_position(self) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `cut_axes_at_radius` | `bool` | `True` | 軸を球の半径で切断します（無限に伸びる代わりに）。**受け付けるもの**: `False` にすると軸が球を貫通します |
| `camera_config` | `dict` | `{"should_apply_shading": True, "exponential_projection": True}` | シェーディング + 指数投影。通常はそのまま |
| `three_d_axes_config` | `dict` | ソース参照 | `get_axes()` のパラメータ。アップストリームのデフォルトには廃止された `tick_frequency` が含まれるため、サンプルでは独自の `AXIS_CFG` に置き換えています |
| `sphere_config` | `dict` | `{"radius": 2, "resolution": (24, 48)}` | `get_sphere()` のデフォルトパラメータ。`get_sphere(**kwargs)` でその場で上書きできます |
| `default_angled_camera_position` | `dict` | `{"phi": 70*DEGREES, "theta": -110*DEGREES}` | サブクラス独自のデフォルト斜めビュー（`ThreeDScene` が保存する `-135°` ではなく `-110°` であることに注意） |
| `low_quality_config` | `dict` | ソース参照 | **気にする必要なし**: これは ManimCE が `-ql` ティアに与える上書き設定です。RTM にはティアがないため、このフィールドは読み取られません |
| `**kwargs` | `Any` | — | `ThreeDScene.__init__` に転送されます |

> **戻り値**: なし（インスタンスを構築します）。

#### サンプル: `SpecialThreeDScene` の変更

`SpecialThreeDScene` は切断された軸、半透明の球、独自のデフォルトビューをもたらします。3つの回避策は3つのアップストリームバグに対応しており、コメントに記述されています。

```python
from types import SimpleNamespace

from real_time_manim import SpecialThreeDScene, ThreeDAxes, VGroup, Line, \
    VectorizedPoint, Text, config, BLUE, YELLOW, UP, DEGREES
from real_time_manim.vulkan_bind import MLWindow, Wait

# アップストリーム manim 0.21 バグ2: デフォルトの three_d_axes_config 内の tick_frequency は
# 0.21 の NumberLine には存在しないため、そのまま渡すと TypeError が発生します。そのエントリを削除します
AXIS_CFG = {
    "num_axis_pieces": 1,
    "axis_config": {
        "unit_size": 2,
        "numbers_with_elongated_ticks": [0, 1, 2],
        "stroke_width": 2,
    },
}


class SpecialDemo(SpecialThreeDScene):
    def __init__(self, **kwargs):
        # アップストリーム manim 0.21 バグ1: SpecialThreeDScene は super().__init__() の前に
        # self.renderer を読み出すため、camera_config だけを持つ代役を詰め込む
        self.renderer = SimpleNamespace(
            camera_config={"pixel_width": config.pixel_width})
        super().__init__(three_d_axes_config=AXIS_CFG, **kwargs)   # tick_frequency を含むデフォルトの軸設定を置き換える

    def get_axes(self):
        # アップストリーム manim 0.21 バグ3: NumberLine には tick_marks 属性がもうないため、
        # 代わりに get_tick_marks() を使用。残りは manim ソースからの逐語
        axes = ThreeDAxes(**self.three_d_axes_config)
        for axis in axes:
            if self.cut_axes_at_radius:
                p0 = axis.get_start()
                p1 = axis.number_to_point(-1)
                p2 = axis.number_to_point(1)
                p3 = axis.get_end()
                new_pieces = VGroup(Line(p0, p1), Line(p1, p2), Line(p2, p3))
                for piece in new_pieces:
                    piece.shade_in_3d = True
                new_pieces.match_style(axis.pieces)
                axis.pieces.submobjects = new_pieces.submobjects
            for tick in axis.get_tick_marks():
                tick.add(VectorizedPoint(1.5 * tick.get_center()))
        return axes

    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # このmanimシーン "self" をRTMウィンドウ "win" にバインド
        self.play = win.play   # move_camera は内部で self.play を呼ぶため、先にウィンドウに接続する
        axes = self.get_axes()   # three_d_axes_config から構築。軸は球の半径で切断される
        sphere = self.get_sphere(color=BLUE, fill_opacity=0.55)   # sphere_config のデフォルト radius=2, resolution=(24, 48)
        cap = Text("SpecialThreeDScene", font_size=32, color=YELLOW)   # 上部タイトル
        self.add_fixed_in_frame_mobjects(cap)   # タイトルを画面に固定
        cap.to_edge(UP)   # タイトルをフレーム上部に移動
        self.add(axes, sphere, cap)   # 軸、球、タイトルをシーンに追加
        self.set_camera_to_default_position()   # default_angled_camera_position (phi=70° theta=-110°) に戻す
        print("default view:", self.get_default_camera_position())   # デフォルトビューをコンソールに出力
        win.play(Wait(0.8))   # 0.8秒待機してデフォルトの斜めビューを確認
        self.move_camera(phi=50 * DEGREES, theta=-150 * DEGREES, run_time=1.4)   # 周回して奥行き感を示す
        win.play(Wait(0.4))   # 0.4秒待機して終了
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: まずアップストリームのバグを3つの回避策（`renderer` の代役、`tick_frequency` の削除、`get_axes` のオーバーライド）で埋め、次に「球の半径で切断された」軸と設定からの半透明の球を構築し、タイトルを固定します。

`set_camera_to_default_position()` はこのサブクラス独自のデフォルト斜めビューに戻り（コンソールには `get_default_camera_position()` の内容も出力されます）、0.8秒の待機後、`move_camera` が一周して奥行き感を示します。

<video src="../../../en_US/01-Scenes-and-Cameras/Special-Scenes/assets/RTM output/02-ThreeDScene-special.mp4" controls width="560"></video>

> 注意: 3つの回避策すべてが必要です（`self.renderer` の代役、`tick_frequency` の削除、`get_tick_marks()`）。どれか1つでも欠けるとクラッシュするので、そのままコピーしてください。これらはRTM固有のパッチではなく、通常のコマンドラインレンダリングでも必要です。
>
> `SpecialThreeDScene` のデフォルトビューは `phi=70° theta=-110°` であり、`ThreeDScene` のコンストラクタに保存されている `-135°` とは異なります。混同しないでください。
>
> `low_quality_config` は ManimCE の `-ql` 低画質ティア向けに用意されています。RTM にはティアがないため、このフィールドが読み取られることはありません。

---

関連: [ThreeDCamera](../カメラ/03-ThreeDCamera-3Dカメラ.md), [MovingCameraScene](01-MovingCameraScene-カメラのパンとズーム.md), [シーンの基本](../シーン/01-シーンの基本.md)
