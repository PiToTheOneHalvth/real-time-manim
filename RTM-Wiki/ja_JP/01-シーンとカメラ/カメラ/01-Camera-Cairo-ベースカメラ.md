# Camera (Cairo ベースカメラ)

すべてのシーンの背後で静かに働くベースカメラ：RTM がウィンドウから自動的に構築するため、手動で構築することはほとんどありません。日常的に使えるのは実質3つだけです：背景色、`is_in_frame` テスト、`use_z_index` 描画順序。

残りのコンストラクタ引数と「ピクセル読み取り / フレーム手動キャプチャ」の API 群は Cairo ピクセルパイプラインに属し、RTM は Vulkan でレンダリングするため配線されていません（下記参照）。

## 引数

### class Camera (コンストラクタ引数)

```python
def __init__(self, background_image: str | None = None, frame_center: Point3D = ORIGIN, image_mode: str = "RGBA", n_channels: int = 4, pixel_array_dtype: str = "uint8", cairo_line_width_multiple: float = 0.01, use_z_index: bool = True, background: PixelArray | None = None, pixel_height: int | None = None, pixel_width: int | None = None, frame_height: float | None = None, frame_width: float | None = None, frame_rate: float | None = None, background_color: ParsableManimColor | None = None, background_opacity: float | None = None, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `background_image` | `str \| None` | `None` | 背景画像のパス; **配線されていません**：背景画像は Cairo ピクセル合成に属し、RTM のベクターレンダリングでは認識されません |
| `frame_center` | `Point3D` | `ORIGIN` | 画面中心; **変更は推奨されません**：CE では画面中心がシフトしますが、RTM の画面は常に中央固定（`is_in_frame` テストの中心のみ変更）のため、2つのエンジンで挙動が異なります |
| `image_mode` | `str` | `"RGBA"` | ピクセルモード; **配線されていません**（ピクセル配列専用; RTM には `pixel_array` がありません） |
| `n_channels` | `int` | `4` | ピクセルチャンネル数; **配線されていません**、同上 |
| `pixel_array_dtype` | `str` | `"uint8"` | ピクセル配列の dtype; **配線されていません**、同上 |
| `cairo_line_width_multiple` | `float` | `0.01` | Cairo 線幅倍率; **配線されていません**：RTM は自身でストロークをラスタライズし、この係数を使用しません |
| `use_z_index` | `bool` | `True` | `z_index` でソートして描画するか; **許容** `True`/`False`、両エンジンで有効（実行時に属性を変更しても機能、サンプル3参照） |
| `background` | `PixelArray \| None` | `None` | 初期背景ピクセル配列; **配線されていません**、ピクセル配列専用 |
| `pixel_height` | `int \| None` | `None` → `config` 参照 | Cairo カメラが記録するピクセル高さ; **RTM の出力を決めません**：出力高さは `MLWindow(w, h)` / レコーダーの `width=`/`height=`（既定 1080）で決まるため、変更しても画面は変わりません |
| `pixel_width` | `int \| None` | `None` → `config` 参照 | Cairo カメラが記録するピクセル幅; 同様に、出力幅は `MLWindow(w, h)`（既定 1920）で決まります |
| `frame_height` | `float \| None` | `None` → `config` 参照 | 論理フレーム高さ（既定8.0）; **変更は推奨されません**：座標は `config` のフレームに従い、そもそもコンストラクタ引数はカメラに届きません |
| `frame_width` | `float \| None` | `None` → `config` 参照 | 論理フレーム幅（既定14.222、`MLWindow` のピクセルアスペクト比で更新）; 同上 |
| `frame_rate` | `float \| None` | `None` → `config` 参照 | Cairo カメラが記録するフレームレート; **RTM の出力を決めません**：フレームレートは `MLWindow(..., fps=)` / レコーダーの `fps=`（既定 60）で決まります |
| `background_color` | `ParsableManimColor \| None` | `None` → `config.background_color` | 背景色; 任意の色を受け付けますが、コンストラクタ引数は渡せないため（下記参照）、プロパティの方が直接的です（サンプル1） |
| `background_opacity` | `float \| None` | `None` → `config.background_opacity` | 背景不透明度 0–1; 読み書き可能ですが、出力には反映されません（サンプル1） |
| `**kwargs` | `Any` | — | 追加のキーワード引数（シグネチャに記載） |

**戻り値**: なし（インスタンスを構築）。`None` の引数はすべて自動的に同名の `config` 値を取得します。

このセクションにビデオがない理由：`Scene` は **クラス** `camera_class` のみを保存し、レンダラーは引数なしの `camera_class()` 呼び出しでカメラを構築するため、コンストラクタ引数が渡せません（渡すには `functools.partial(Camera, ...)` かデフォルトをオーバーライドするサブクラスが必要です）。

そして、これらの引数は努力に見合いません：

- ピクセルパイプラインパラメータ（RTM ではまったく使用されない）;
- 背景関連の2つ — プロパティを直接変更してください（サンプル1）;
- `use_z_index` — 実行時に属性を変更しても同じように機能します（サンプル3）。

### Camera.background_color / Camera.background_opacity (プロパティ)

```python
def background_color(self) -> ManimColor:
def background_color(self, color: ManimColor) -> None:
def background_opacity(self) -> float:
def background_opacity(self, alpha: float) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color` | `ManimColor` | — | 割り当てると即座に背景を再構築します; **許容** 任意の色文字列または定数 (`"#1E3A5F"`, `BLUE`, …) |
| `alpha` | `float` | — | 0–1; **読み書き可能だが、出力画像は変化しません** — ビデオは RGB のみを保存し、アルファチャンネルがありません |

**戻り値**: getter は `ManimColor` / `float` を返します; setter は何も返さず、割り当ては即座に反映されます（次のフレームのアニメーションを待つ必要はありません）。

#### サンプル: background_color / background_opacity

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class BackgroundDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        sq = Square(color=BLUE).set_fill(BLUE, 0.8)   # 参照用の青い正方形
        cap = Text("default background", font_size=32, color=YELLOW).to_edge(UP)   # 上部にキャプション
        self.add(sq, cap)   # 正方形とキャプションをシーンに追加
        win.play(FadeIn(sq), run_time=1.0)   # 正方形がフェードイン: この時点ではまだデフォルトの黒背景
        win.play(Wait(0.9))   # 0.9秒保持
        self.camera.background_color = "#1E3A5F"   # 背景色を変更: 割り当ては即座に反映
        cap.become(Text("background_color = '#1E3A5F'", font_size=32, color=YELLOW).to_edge(UP))   # キャプションを背景色に合わせて置換
        win.play(Wait(1.5))   # 1.5秒保持して紺色の背景を確認
        self.camera.background_opacity = 0.6   # 背景不透明度を変更: 読み書き可能
        info = Text("background_opacity = 0.6 (video unchanged)", font_size=26, color=WHITE).next_to(cap, DOWN)   # 不透明度を読み取る: 出力は不透明な MP4
        self.add(info)   # 読み取り値をシーンに追加
        win.play(Wait(1.6))   # 1.6秒保持: 画面はフェードしない
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 最初に青い正方形を表示します; この時点では背景は still manim のデフォルトの黒です。

その後、`self.camera.background_color = "#1E3A5F"` の一行で背景が紺色に切り替わります — アニメーションを再生する必要はなく、割り当てが行われた瞬間に画像が変わり、ビデオ内で背景色がジャンプするのがはっきり見えます。

次に `background_opacity = 0.6` と書き、現在の値を画面に表示します: 値は読み書きできますが、出力は不透明な MP4（RGB のみ）なので、後半の画像は変化しません。

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-background.mp4" controls width="560"></video>

> 注意:
>
> - 背景色はいつでも変更でき、即座に反映されるため、「色交換トランジション」に追加のアニメーションは不要です。
> - `background_opacity` はカメラに記録された単なる数値で、ビデオ書き出し時に破棄されます — 半透明効果には mobject 自身の `fill_opacity` を設定し、背景がフェードすることは期待しないでください。
> - `MLWindow(w, h)` は要求したサイズのまま出力されます。合法でも未テストの組み合わせでは1行の通知が表示され、範囲外のサイズは `OutputFormatError` を送出します。

### Camera.is_in_frame(mobject)

```python
def is_in_frame(self, mobject: Mobject) -> bool:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | — | テスト対象のオブジェクト; **許容** 任意の mobject（子オブジェクトは個別にカウントされません） |

**戻り値**: `bool`。ビューファインダー境界に対する純粋な数学的テストです。オブジェクト全体が画面外なら `False` を返し、**わずかでも見えていれば `True` とカウントされます**（RTM ではビューファインダーは現在のフレームに従います：既定の 1920×1080 は 14.222×8 に対応し、`config.frame_width` は `MLWindow(w, h)` のアスペクト比で変わります。中心は `ORIGIN`；`MovingCamera` の場合はその `frame` から計算されます）。

#### サンプル: is_in_frame

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class IsInFrameDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        near = Square(color=BLUE).set_fill(BLUE, 0.8)   # 画面中央の正方形: ビューファインダー内
        far = Circle(radius=0.8, color=RED).shift(RIGHT * 10)   # 遠くの円: ビューファインダー外
        cap = Text("camera.is_in_frame(mobject) -> bool", font_size=30, color=YELLOW).to_edge(UP)   # 上部にキャプション
        info = Text("square=%s  circle=%s" % (self.camera.is_in_frame(near), self.camera.is_in_frame(far)),
                    font_size=28, color=WHITE).next_to(cap, DOWN)   # 最初の読み取り: 正方形 True、円 False
        self.add(near, far, cap, info)   # 4つのオブジェクトをシーンに追加
        win.play(FadeIn(near), run_time=1.0)   # 正方形がフェードイン
        win.play(Wait(1.0))   # 1.0秒保持
        win.play(near.animate.shift(RIGHT * 8.5), run_time=1.5)   # 正方形をビューファインダー外に押し出す
        info.become(Text("after move: square=%s" % self.camera.is_in_frame(near),
                    font_size=28, color=WHITE).next_to(cap, DOWN))   # 2回目の読み取り: 正方形は False に変わる
        win.play(Wait(1.6))   # 1.6秒保持して終了
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 画面中央に正方形、はるか右に円（完全に見えないほど遠い）を配置し、まず `is_in_frame` の結果を画面に表示します — 正方形 `True`、円 `False`。その後、正方形を画面外にスライドさせ、アニメーション後に再テストすると読み取りが `False` に変わります。

このテストは純粋な幾何計算であり、レンダリングに触れないため、いつ呼び出しても即座に返ります。「オブジェクトがフレームから出たらショットを切り替える」といったロジックによく使われます。

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-is_in_frame.mp4" controls width="560"></video>

> 注意:
>
> - 基準は「ビューファインダーと交差するか」であり、半分画面外のオブジェクトでも `True` を返します。`RIGHT * 10` に配置してシーンに追加された円は完全に見えず、それが `False` の効果です — 画面上にあるかどうかを推測する必要はなく、尋ねればよいのです。
> - 通常の `Camera` のビューファインダーは現在のフレームに従います（既定 14.222×8、`MLWindow` のアスペクト比で更新）。`frame_center` はテストの中心もずらしますが（ただし画像は動きません、上の表参照）、確信がなければ `frame_center` はいじらないでください。

### Camera.use_z_index

**機能**: `z_index` でソートして描画するかどうか。属性は読み書き可能（`True`/`False`）で、変更は次のフレームから有効になります。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `use_z_index` | `bool` | `True` | **許容** `True`（`z_index` でソート、大きい `z_index` が上に描画）/ `False`（追加順で描画、後から追加したものが上） |

**戻り値**: なし（通常の属性割り当て）。

#### サンプル: use_z_index

```python
from real_time_manim import (
    BLUE, RED, WHITE, YELLOW,
    DOWN, LEFT, RIGHT, UP,
    Circle, FadeIn, Scene, Square, Text,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class UseZIndexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        a = Square(color=BLUE).set_fill(BLUE, 0.9).shift(LEFT * 0.4)   # 青い正方形: 最初にシーンに追加
        a.z_index = 1   # 高い z 順序: use_z_index=True のときに上に描画
        b = Square(color=RED).set_fill(RED, 0.9).shift(RIGHT * 0.4)   # 赤い正方形: 後からシーンに追加
        b.z_index = 0   # 低い z 順序: 追加順のみで描画するときに上になる
        cap = Text("use_z_index=True", font_size=32, color=YELLOW).to_edge(UP)   # 上部にキャプション
        self.add(a, b, cap)   # a と b をシーンに追加
        win.play(Wait(1.7))   # 1.7秒保持: 青が上 (z_index でソートして描画)
        self.camera.use_z_index = False   # z 順序をオフ: 追加順で描画に切り替え
        cap.become(Text("use_z_index=False", font_size=32, color=YELLOW).to_edge(UP))   # キャプションを更新
        win.play(Wait(1.7))   # 1.7秒保持: 赤が上 (後から追加したものが上)
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 2つの半透明な正方形がオフセット付きで重なっています。青は先に追加されましたが `z_index=1`、赤は後から追加されましたが `z_index=0` です。

前半では `use_z_index=True`（デフォルト）で `z_index` によりソートされ、重なり部分は青が赤の上に来ます。中盤で `self.camera.use_z_index = False` の一行が z 順序をオフにし、即座に追加順描画に切り替わり、重なりが赤が青の上に反転します。

同じ位置の同じ2つのオブジェクト。この1つのブール値を変更するだけで、積み重なり全体が逆転します。

<video src="../../../en_US/01-Scenes-and-Cameras/Cameras/assets/RTM output/01-Camera-use_z_index.mp4" controls width="560"></video>

> 注意: これは実行時属性であり、カメラを再構築する必要はありません — コンストラクタ引数は `Camera` に入りません（このページの上部参照）。単に `self.camera.use_z_index = False` と書くだけです。
>
> また、2つのオブジェクトが同じ `z_index` を持つ場合、2つのモードはまったく同じに見えます（どちらも追加順に従います）。違いを見るには、サンプルのようにオブジェクトに異なる `z_index` 値を与える必要があります。

### ピクセル読み取りと手動キャプチャ (capture_mobjects / capture_mobject / get_image / set_background_from_func)

```python
def capture_mobjects(self, mobjects: Iterable[Mobject], **kwargs: Any) -> None:
def capture_mobject(self, mobject: Mobject, **kwargs: Any) -> None:
def get_image(self, pixel_array: PixelArray | list | tuple | None = None) -> Image.Image:
def set_background_from_func(self, coords_to_colors_func: Callable[[np.ndarray], np.ndarray]) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobjects` | `Iterable[Mobject]` | — | `capture_mobjects`: キャプチャするオブジェクト群 |
| `mobject` | `Mobject` | — | `capture_mobject`: キャプチャする単一オブジェクト |
| `**kwargs` | `Any` | — | `get_mobjects_to_display` に転送されます。例: `excluded_mobjects=[...]` |
| `pixel_array` | `PixelArray \| list \| tuple \| None` | `None` | `get_image`: `None` の場合、現在のフレームを取得 |
| `coords_to_colors_func` | `Callable[[np.ndarray], np.ndarray]` | — | `set_background_from_func`: (x,y) 座標ペアを受け取り、4要素の RGBA float 配列を出力 |

**戻り値**: `capture_mobjects` / `capture_mobject` / `set_background_from_func` は何も返しません; `get_image` は `PIL.Image.Image` を返します。

**ビデオなし**: これら4つは Cairo ピクセルアレイパイプラインの API です — 画像を `camera.pixel_array` に描画し読み戻します。RTM は Vulkan ベクターレンダリングを使用し、描画後は直接ウィンドウ/エンコーダーに送られるため、読み取り可能なピクセルアレイが存在せず、これらの呼び出しで現在のフレームの画像を取得できません。

「フレームを取得」するには、`fast_record_scene` でクリップを生成し、ffmpeg でフレームを抽出してください。

**さらに区別**: **カメラ**の `background_image`（コンストラクタ引数）は RTM では配線されていません（このページ上部の引数表参照）。ここで言及しているのは **mobject** 用の `Mobject.color_using_background_image` です。RTM はその画像の平均色のみをオブジェクトのストローク色として使用します（`real_time_manim/background_color.py:1-40`）。これは「フレームを背景として取得する」こととは無関係であり、フレーム取得メソッドでもありません。

---

関連: [MovingCamera](02-MovingCamera-可動カメラ.md), [ThreeDCamera](03-ThreeDCamera-3Dカメラ.md), [MovingCameraScene](../特殊シーン/01-MovingCameraScene-カメラのパンとズーム.md), [シーンの基本](../シーン/01-シーンの基本.md)
