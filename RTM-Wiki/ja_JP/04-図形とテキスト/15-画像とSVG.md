# 画像とSVG

ビットマップ写真とSVGベクターファイルをシーンに配置するためのエントリクラス。クラスごとに1つのサンプルがあり、各サンプルはそのクラスの**変更可能なパラメータ**を1回ずつ変更します（`ImageMobjectFromCamera` と `VMobjectFromSVGPath` は以前は「個別に撮影されない」ものでしたが、今回追加されました）。

> **3つの簡単な落とし穴（すべてサンプルで確認済み、両エンジンで同一）**
> 1. クラス名は **`ImageMobject`**（小文字の `m`）であり、古いドキュメントの `ImageMObject` ではありません。`real_time_manim` はトップレベルで `ImageMobject`、`ImageMobjectFromCamera`、`SVGMobject`、`VMobjectFromSVGPath`、`Camera` をエクスポートします。`AbstractImageMobject` はトップレベルには**なく**、`manim.mobject.types.image_mobject` からインポートする必要があります（通常は直接構築しません）。
> 2. `SVGMobject(..., svg_default={...})` は**全体**のデフォルトスタイルテーブルです：すべてのキーが存在する必要があります（`color` / `fill_color` / `fill_opacity` / `stroke_color` / `stroke_opacity` / `stroke_width` / `opacity`）。キーが1つでも欠けていると `KeyError: 'color'` が発生します。
> 3. `VMobjectFromSVGPath(path_obj, ...)` は**既に解析済みの `svgelements.Path`** を要求します（`se.Path("M 0 0 L 2 0 L 2 2 Z")`）。`d` 文字列を直接渡すと `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` が発生します。このページの古い表に書かれていた `str` は誤りです。

## 引数

### `ImageMobject`

```python
def __init__(self, filename_or_array: StrPath | np.ndarray, scale_to_resolution: int = 1080, invert: bool = False, image_mode: str = "RGBA", **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `filename_or_array` | `str \| Path \| np.ndarray` | required | 画像パス（png/jpg…）またはピクセル配列。サンプルでは `../../en_US/04-Shapes-and-Text/assets/demo_photo.png` を使用します。 |
| `scale_to_resolution` | `int` | `1080` | 画像がスケーリングされる目標解像度の高さ。`120` に設定して `NEAREST` と組み合わせると、はっきりとピクセル化されます。 |
| `invert` | `bool` | `False` | 色反転（スキャン画像や暗い背景の画像でよく使われます） |
| `image_mode` | `str` | `'RGBA'` | ピクセルモード（`'RGBA'` はアルファチャンネルあり、`'RGB'` はなし） |

メソッド： `set_opacity(alpha)`、`get_pixel_array()`（`(H, W, 4)` の `uint8` 配列を返す）、`set_resampling_algorithm(algorithm)`。

#### サンプル： デフォルト / 低解像度 + `NEAREST` / `invert` / `set_opacity` + `image_mode` / ピクセル配列の読み取り

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        title = Text("15-ImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書き込む
        photo = os.path.join(ASSETS, "demo_photo.png")   # "filename_or_array" パラメータ：画像パス

        # —— デフォルト： scale_to_resolution=1080 ——
        a = ImageMobject(photo).scale_to_fit_width(3.6).move_to([-4.4, 0.9, 0])
        cap = Text("default", font_size=18, color=GREY_B).next_to(a, DOWN, buff=0.3)
        win.play(FadeIn(a), FadeIn(cap), run_time=1.0)

        # —— scale_to_resolution を下げる + NEAREST リサンプリング：ピクセル化 ——
        b = ImageMobject(photo, scale_to_resolution=120)   # "scale_to_resolution" パラメータ
        b.set_resampling_algorithm(Image.Resampling.NEAREST)   # "set_resampling_algorithm" メソッド
        b.scale_to_fit_width(3.6).move_to([0, 0.9, 0])
        cap2 = Text("scale_to_resolution=120 + NEAREST", font_size=18, color=GREY_B).next_to(b, DOWN, buff=0.3)
        win.play(FadeIn(b), FadeIn(cap2), run_time=1.0)

        # —— invert=True：色を反転 ——
        c = ImageMobject(photo, invert=True).scale_to_fit_width(3.6).move_to([4.4, 0.9, 0])   # the "invert" parameter
        cap3 = Text("invert=True", font_size=18, color=GREY_B).next_to(c, DOWN, buff=0.3)
        win.play(FadeIn(c), FadeIn(cap3), run_time=1.0)

        # —— set_opacity + image_mode：別の画像の上に半透明で重ねる ——
        d = ImageMobject(photo, image_mode="RGB").scale_to_fit_width(3.0).move_to([-1.4, -1.9, 0])   # the "image_mode" parameter
        e = ImageMobject(photo).scale_to_fit_width(3.0).move_to([-0.2, -1.9, 0])   # the one underneath
        d.set_opacity(0.5)   # "set_opacity(alpha)" メソッド
        cap4 = Text("set_opacity(0.5)  image_mode='RGB'", font_size=18, color=GREY_B).next_to(d, DOWN, buff=0.3)
        win.play(FadeIn(e), FadeIn(d), FadeIn(cap4), run_time=1.2)

        # —— get_pixel_array：ピクセル配列の形状を読み取りとして表示 ——
        arr = d.get_pixel_array()   # "get_pixel_array()" メソッド
        cap5 = Text("pixel_array %s %s" % (arr.shape, arr.dtype),
                    font_size=18, color=GREY_B).next_to(e, DOWN, buff=1.0)
        win.play(FadeIn(cap5), run_time=0.9)
        win.play(Wait(1.6))   # 結果を見るために一時停止
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2： ImageMobjectFromCamera —— カメラ画像を画像として使用
```

このコードの動作：同じファイルを5回描画します。

- 1つ目はデフォルト（`scale_to_resolution=1080`）を使用します。
- 2つ目は解像度を120に下げ、リサンプリングアルゴリズムを `NEAREST` に切り替えます。拡大するとモザイクタイルのように見えます。
- 3つ目は `invert=True` で、すべての色が反転します。
- 4つ目は `image_mode='RGB'` で `set_opacity(0.5)` を使用し、同じ画像の別コピーの上に半透明で重ねます。下の画像が透けて見えます。
- 最後に `get_pixel_array()` の形状とdtypeを読み取りとして表示します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-image.mp4" controls width="560"></video>

> 注意: `scale_to_resolution` は「読み込み時にピクセルがどれだけ削減されるか」を決定し、画面に表示される画像の大きさは `.scale()` / `.set(height=…)` で決まります。モザイクは両方が小さい場合にのみ見えるため、サンプルでは意図的に両方を下げています。

### `ImageMobjectFromCamera`

```python
def __init__(self, camera: MovingCamera, default_display_frame_config: dict | None = None, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `camera` | `Camera` | required | 元となるカメラ。シーン内では `self.camera` であり、内容を取り込むには先に `capture_mobject(...)` を呼び出して `pixel_array` に画像を取り込む必要があります。 |
| `default_display_frame_config` | `dict \| None` | `{"stroke_width": 3, "stroke_color": WHITE, "buff": 0}` | 外枠のデフォルトスタイル。サンプルでは太い黄色の枠 `{"stroke_width": 6, "stroke_color": YELLOW, "buff": 0}` を指定します。 |

メソッド： `add_display_frame(**kwargs)`（後から外枠を追加・変更。kwargsは `default_display_frame_config` を上書きします）、`get_pixel_array()`。

#### サンプル： `capture_mobject` + コンストラクタの枠 + `add_display_frame`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ImageFromCameraDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        title = Text("15-ImageMobjectFromCamera", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書き込む

        # —— まずシーンにいくつかのオブジェクトを配置し、カメラで「撮影」する ——
        sq = Square(side_length=1.5, color=BLUE).move_to([-2.4, 1.4, 0])
        tri = Triangle(color=GREEN).scale(0.9).move_to([0.4, 1.4, 0])
        dot = Dot([2.6, 1.4, 0], color=ORANGE, radius=0.35)
        win.play(Create(sq), Create(tri), FadeIn(dot), run_time=1.0)
        self.camera.capture_mobject(VGroup(sq, tri, dot))   # この3つのオブジェクトをカメラのピクセル配列に描画

        # —— default_display_frame_config：構築時に枠のスタイルを指定 ——
        img = ImageMobjectFromCamera(self.camera,
                                     default_display_frame_config={"stroke_width": 6, "stroke_color": YELLOW, "buff": 0})   # "camera / default_display_frame_config" パラメータ
        img.set(height=2.4).move_to([-3.6, -1.3, 0])
        win.play(FadeIn(img), run_time=1.3)   # 枠は太い黄色

        # —— add_display_frame：後から枠を追加（スタイルを上書き可能） ——
        img2 = ImageMobjectFromCamera(self.camera)   # "camera" パラメータ
        img2.set(height=2.4).move_to([0.8, -1.3, 0])
        img2.add_display_frame(stroke_color=TEAL, buff=0.1)   # "add_display_frame(**kwargs)" メソッド
        win.play(FadeIn(img2), run_time=1.3)
        win.play(Wait(1.6))   # 結果を見るために一時停止
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル3： AbstractImageMobject —— ピクセル配列の3つのメソッド ===
```

このコードの動作：まずシーンに3つのオブジェクト（正方形、三角形、点）を配置し、`self.camera.capture_mobject(...)` でカメラに「撮影」します。その後、同じカメラ画像から2つの画像オブジェクトを作成します。左側は構築時に太い黄色の枠を指定し（`default_display_frame_config`）、右側はデフォルトの枠を使用した後、`add_display_frame(stroke_color=TEAL, buff=0.1)` でティール色の枠に変更します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-imagefromcamera.mp4" controls width="560"></video>

> 注意: カメラの `pixel_array` はその**瞬間**のものを取得するため、順序は「オブジェクトを配置 → `capture_mobject` → 画像オブジェクトを構築」です。後にシーンを変更しても、この画像には反映されません（静止スナップショットです）。

### `AbstractImageMobject`

```python
def __init__(self, scale_to_resolution: int, pixel_array_dtype: str = "uint8", resampling_algorithm: Resampling = Resampling.BICUBIC, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `scale_to_resolution` | `int` | required | 目標解像度の高さ（具体的なクラス `ImageMobject` が `1080` を埋めます） |
| `pixel_array_dtype` | `str` | `'uint8'` | ピクセル配列の型。サンプルでは `"uint8"` を指定し、読み取りとして表示します。 |
| `resampling_algorithm` | `Resampling` | `BICUBIC` | スケーリング時に使用されるリサンプリングアルゴリズム。サンプルでは `Image.Resampling.BICUBIC` と `NEAREST` を比較します。 |

**直接構築しないでください**（抽象基底クラスであり、トップレベルでもエクスポートされていません）。ピクセル配列とリサンプリングに関心がある場合は、そのメソッド — `get_pixel_array()`、`set_resampling_algorithm(...)`、`set_color(...)` — を使用してください。

#### サンプル： `NEAREST` + `set_color` + `BICUBIC` 比較

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class AbstractImageDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        title = Text("15-AbstractImageMobject", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書き込む
        photo = os.path.join(ASSETS, "demo_photo.png")

        # —— 抽象基底クラスは直接構築しない：具体的なインスタンスを取得してそのメソッドを使う ——
        img = ImageMobject(photo, scale_to_resolution=200, pixel_array_dtype="uint8")   # "scale_to_resolution / pixel_array_dtype" パラメータ
        img.set_resampling_algorithm(Image.Resampling.NEAREST)   # "set_resampling_algorithm" メソッド
        img.scale_to_fit_width(4.6).move_to([-3.4, 0.4, 0])   #fit to width: native width is pixels/100; scale(1.3) floods the screen
        arr = img.get_pixel_array()   # "get_pixel_array()" メソッド
        cap = Text("dtype=%s shape=%s" % (arr.dtype, arr.shape),
                   font_size=18, color=GREY_B).next_to(img, DOWN, buff=0.35)
        win.play(FadeIn(img), FadeIn(cap), run_time=1.2)

        # —— set_color：全体を着色 ——
        img.set_color(RED)   # "set_color(color)" メソッド
        cap2 = Text("set_color(RED)", font_size=18, color=GREY_B).next_to(cap, DOWN, buff=0.2)
        win.play(FadeIn(cap2), run_time=0.9)

        # —— 同じ画像を異なるリサンプリングアルゴリズム（BICUBIC）で：より滑らかなエッジ ——
        img2 = ImageMobject(photo, scale_to_resolution=200, resampling_algorithm=Image.Resampling.BICUBIC)   # "resampling_algorithm" パラメータ
        img2.set(height=img.height).move_to([2.6, 0.4, 0])
        cap3 = Text("resampling=BICUBIC", font_size=18, color=GREY_B).next_to(img2, DOWN, buff=0.35)
        win.play(FadeIn(img2), FadeIn(cap3), run_time=1.0)
        win.play(Wait(1.6))   # 結果を見るために一時停止
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル4： SVGMobject —— ベクターファイル ===============================
```

このコードの動作：`ImageMobject` インスタンスを使用して基底クラスのインターフェースを示します。

- まず `scale_to_resolution=200` と `pixel_array_dtype="uint8"` を指定し、`NEAREST` リサンプリングを行い、`get_pixel_array()` のdtypeとshapeを一度読み取って下に表示します。
- 次に `set_color(RED)` で画像全体を着色します。
- 右側には同じ画像を `resampling_algorithm=BICUBIC` で配置し、左側よりもエッジが滑らかになります。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-abstractimage.mp4" controls width="560"></video>

> 注意: `set_color()` は画像全体に「色の層を重ねる」ものであり（乗算）、パレット置換ではありません。フェードイン/アウトには `set_opacity()` の方が自然です。

### `SVGMobject`

```python
def __init__(self, file_name: str | Path | None = None, should_center: bool = True, height: float | None = 2, width: float | None = None, color: ManimColor | None = None, opacity: float | None = None, fill_color: ManimColor | None = None, fill_opacity: float | None = None, stroke_color: ManimColor | None = None, stroke_opacity: float | None = None, stroke_width: float | None = None, svg_default: dict | None = None, path_string_config: dict | None = None, use_svg_cache: bool = True, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `file_name` | `str \| Path \| None` | `None` | SVGファイルパス（サンプルでは `../../en_US/04-Shapes-and-Text/assets/demo_icon.svg` を使用） |
| `should_center` | `bool` | `True` | 形状を原点に移動して中央に配置するかどうか。`False` にするとファイル内の座標原点を保持します。 |
| `height` | `float \| None` | `2` | 読み込み後の高さ（サンプルでは `1.1`, `1.5` を使用） |
| `width` | `float \| None` | `None` | 幅でスケール（`height` と `width` のどちらかを選択。サンプルでは `2.2` を使用） |
| `color` | `ManimColor \| None` | `None` | 全体に適用する単一色（塗りとストロークの両方が変わります）。サンプルでは `WHITE` を使用。 |
| `opacity` | `float \| None` | `None` | 全体の不透明度。サンプルでは `0.6` を使用。 |
| `fill_color` | `ManimColor \| None` | `None` | 塗り色。サンプルでは `TEAL` を使用。 |
| `fill_opacity` | `float \| None` | `None` | 塗りの不透明度。サンプルでは `0.8` を使用。 |
| `stroke_color` | `ManimColor \| None` | `None` | ストローク色。サンプルでは `ORANGE` を使用。 |
| `stroke_opacity` | `float \| None` | `None` | ストロークの不透明度。サンプルでは `1.0` を使用。 |
| `stroke_width` | `float \| None` | `None` | ストローク幅。サンプルでは `8` を使用。 |
| `svg_default` | `dict \| None` | `None` | **全体**のデフォルトスタイルテーブル（すべてのキーが必要。欠けると `KeyError: 'color'`）。通常は上記の `fill_*` / `stroke_*` パラメータの方が簡単です。 |
| `path_string_config` | `dict \| None` | `None` | 各パスの解析に渡される設定（例： `{"long_lines": True}`） |
| `use_svg_cache` | `bool` | `True` | 同じファイルの解析キャッシュを再利用するか。描画を比較する場合はオフにします。 |

`SVGMobject` を返します（そのサブオブジェクトは個々のパスであり、それぞれ再着色・アニメーション可能）。`Text` 自体はこのクラスのサブクラスです。

#### サンプル： デフォルト / `height` + `color` / `width` / `should_center` / 塗りとストロークのセット / `svg_default` / パスごとの再着色

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        title = Text("15-SVGMobject", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書き込む
        icon_path = os.path.join(ASSETS, "demo_icon.svg")   # "file_name" パラメータ

        # —— デフォルト： height=2, should_center=True ——
        i1 = SVGMobject(icon_path).move_to([-5.4, 0.9, 0])
        win.play(FadeIn(i1), FadeIn(Text("default", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.2)), run_time=1.0)

        # —— height / color：高さを変えて色を統一 ——
        i2 = SVGMobject(icon_path, height=1.1, color=WHITE).move_to([-2.8, 0.9, 0])   # "height / color" パラメータ
        win.play(FadeIn(i2), FadeIn(Text("height=1.1 color=WHITE", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.2)), run_time=1.0)

        # —— width：幅でスケール（height と width のどちらかを選択） ——
        i3 = SVGMobject(icon_path, width=2.2).move_to([0.2, 0.9, 0])   # "width" パラメータ
        win.play(FadeIn(i3), FadeIn(Text("width=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.2)), run_time=1.0)

        # —— should_center=False：中央に配置しない（原点はファイルの原点のまま） ——
        i4 = SVGMobject(icon_path, height=1.1, should_center=False).move_to([2.6, 0.9, 0])   # "should_center" パラメータ
        win.play(FadeIn(i4), FadeIn(Text("should_center=False", font_size=18, color=GREY_B).next_to(i4, DOWN, buff=0.2)), run_time=1.0)

        # —— 塗り/ストロークのセット + opacity ——
        i5 = SVGMobject(icon_path, height=1.5, opacity=0.6, fill_color=TEAL, fill_opacity=0.8,
                        stroke_color=ORANGE, stroke_opacity=1.0, stroke_width=8,
                        use_svg_cache=False).move_to([-4.6, -2.0, 0])   # "opacity / fill_* / stroke_* / use_svg_cache" パラメータ
        win.play(FadeIn(i5), FadeIn(Text("fill/stroke set", font_size=18, color=GREY_B).next_to(i5, DOWN, buff=0.2)), run_time=0.6)

        # —— svg_default / path_string_config：ファイル内のデフォルトスタイルを上書き ——
        # svg_default は**全体**のデフォルトスタイルテーブル（すべてのキーが必要。1つでも欠けるとKeyError）
        i6 = SVGMobject(icon_path, height=1.5,
                        svg_default={"color": None, "fill_color": RED, "fill_opacity": 1.0,
                                     "stroke_color": YELLOW, "stroke_opacity": 1.0,
                                     "stroke_width": 6, "opacity": None},
                        path_string_config={"long_lines": True}).move_to([-1.4, -2.0, 0])   # "svg_default / path_string_config" パラメータ
        win.play(FadeIn(i6), FadeIn(Text("svg_default={full style table}", font_size=18, color=GREY_B).next_to(i6, DOWN, buff=0.2)), run_time=0.6)

        # —— サブオブジェクトは個々のパス：1つずつ再着色できる ——
        i7 = SVGMobject(icon_path, height=1.5).move_to([2.2, -2.0, 0])
        i7[0].set_color(PURPLE)   # 最初のパス（星）
        i7[1].set_color(GREEN)   # 2番目のパス（円）
        win.play(FadeIn(i7), FadeIn(Text("i7[0] / i7[1] recoloured", font_size=18, color=GREY_B).next_to(i7, DOWN, buff=0.2)), run_time=0.6)
        win.play(Wait(1.6))   # 結果を見るために一時停止
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル5： VMobjectFromSVGPath —— 手元にパスデータがある場合 =================
```

このコードの動作：同じアイコンの7つのテイク。

- デフォルト：高さ2、中央配置。
- `height=1.1` に加えて `color=WHITE`。
- `width=2.2`。
- `should_center=False`：原点に戻されていないのがわかります。
- `opacity` + `fill_color/fill_opacity` + `stroke_color/stroke_opacity/stroke_width` を同時に指定し、`use_svg_cache=False` を使用。
- `svg_default` に全体のスタイルテーブル（赤の塗り、黄色のストローク）を指定し、`path_string_config` と併用。
- 最後に `i7[0]`（星）と `i7[1]`（円）を紫と緑に着色し、サブオブジェクトが個々のパスであることを示します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svg.mp4" controls width="560"></video>

> 注意: `color` は塗りとストロークの両方を上書きするため、塗りとストロークを異なる色にしたい場合は `color` を使わずに `fill_color` + `stroke_color` を使用してください。`svg_default` を指定するとデフォルトスタイルの**セット全体が置き換え**られます（マージされません）。そのためサンプルでは7つのキーすべてを書いています。

### `VMobjectFromSVGPath`

```python
def __init__(self, path_obj: svgelements.Path, long_lines: bool = False, should_subdivide_sharp_curves: bool = False, should_remove_null_curves: bool = False, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `path_obj` | `svgelements.Path` | required | **既に解析済みの**パスオブジェクト： `se.Path("M 0 0 L 2 0 L 2 2 Z")`。`str` を渡すと `AttributeError: 'str' object has no attribute 'approximate_arcs_with_quads'` が発生します。 |
| `long_lines` | `bool` | `False` | 長い直線セグメントの分割方法（サンプルでは `True` を比較） |
| `should_subdivide_sharp_curves` | `bool` | `False` | 鋭い角で分割するか（サンプルでは `True` を使用） |
| `should_remove_null_curves` | `bool` | `False` | ゼロ長セグメントを削除するか（サンプルでは `True` を使用。パスに重複点を意図的に2つ入れています） |

`Text` / `MathTex` のすべてのグリフ葉はこの種類のオブジェクトです（つまり、実際には日常的に描画されています）。自分で構築する必要があるのは「手元に `d` データしかなく、SVGファイルがない」場合だけです。

#### サンプル： 三角形 / `long_lines` / 3つのスイッチ / SVGファイルからコピーした `d`

```python
import os
import sys
import svgelements as se
from PIL import Image
from real_time_manim import (
    Scene, ImageMobject, ImageMobjectFromCamera, SVGMobject, VMobjectFromSVGPath,
    Square, Circle, Triangle, Dot, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class SVGPathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" をRTMウィンドウ "win" にバインド
        title = Text("15-VMobjectFromSVGPath", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書き込む

        # —— path_obj は既に解析済みの svgelements.Path である必要（文字列を直接渡すとエラー） ——
        tri = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 Z"), color=TEAL).move_to([-4.4, 1.0, 0])   # "path_obj" パラメータ
        win.play(Create(tri), FadeIn(Text("se.Path(\"M 0 0 L 2 0 L 2 2 Z\")", font_size=18, color=GREY_B).next_to(tri, DOWN, buff=0.25)), run_time=1.2)

        # —— long_lines：長い直線セグメントの分割方法 ——
        curve = VMobjectFromSVGPath(se.Path("M 0 0 C 1 0 2 1 2 2 L 5 2 Z"),
                                    long_lines=True, color=GOLD).move_to([-0.9, 1.0, 0])   # "long_lines" パラメータ
        win.play(Create(curve), FadeIn(Text("long_lines=True", font_size=18, color=GREY_B).next_to(curve, DOWN, buff=0.25)), run_time=1.2)

        # —— should_subdivide_sharp_curves：鋭い角で分割 ——
        sharp = VMobjectFromSVGPath(se.Path("M 0 0 L 2 0 L 2 2 L 0 2 Z"),
                                    should_subdivide_sharp_curves=True, color=ORANGE).move_to([2.8, 1.0, 0])   # "should_subdivide_sharp_curves" パラメータ
        win.play(Create(sharp), FadeIn(Text("should_subdivide_sharp_curves=True", font_size=18, color=GREY_B).next_to(sharp, DOWN, buff=0.25)), run_time=1.2)

        # —— should_remove_null_curves：ゼロ長セグメントを削除 ——
        nulls = VMobjectFromSVGPath(se.Path("M 0 0 L 0 0 L 2 0 L 2 0 L 2 2 Z"),
                                    should_remove_null_curves=True, color=PURPLE).move_to([-3.0, -2.0, 0])   # "should_remove_null_curves" パラメータ
        win.play(Create(nulls), FadeIn(Text("should_remove_null_curves=True", font_size=18, color=GREY_B).next_to(nulls, DOWN, buff=0.25)), run_time=1.2)

        # —— SVGファイルからコピーした d も同じように使える ——
        star = VMobjectFromSVGPath(se.Path("M 60 8 L 74 45 L 114 45 L 82 68 L 94 106 L 60 82 L 26 106 L 38 68 L 6 45 L 46 45 Z"),
                                   color=YELLOW).scale(0.02).move_to([1.2, -2.0, 0])
        win.play(Create(star), FadeIn(Text("d copied from demo_icon.svg", font_size=18, color=GREY_B).next_to(star, DOWN, buff=0.25)), run_time=0.6)
        win.play(Wait(1.6))   # 結果を見るために一時停止
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：4つの `d` 文字列を `se.Path(...)` に渡して解析し、`VMobjectFromSVGPath` に渡します。

- 三角形：最も基本的な使用法。
- 曲線を含むパス：`long_lines=True` と組み合わせ。
- 正方形：`should_subdivide_sharp_curves=True` と組み合わせ。
- 重複点を含むパス：`should_remove_null_curves=True` と組み合わせ。

最後に星の `d` を `demo_icon.svg` からコピーし、同じ方法で描画します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/15-Images-and-SVG-svgpath.mp4" controls width="560"></video>

> 注意: 3つのスイッチ `long_lines` / `should_subdivide_sharp_curves` / `should_remove_null_curves` に関するコメントには「OpenGLレンダラーでのみ有効」とあります。非OpenGLパスではこれらを渡してもエラーは発生せず、形状は変化しません。サンプルでは比較しやすいようにすべて描画しています。

---

関連: [テキスト](08-テキスト.md) · [Brace アノテーション](16-Brace-アノテーション.md) · [コンテナ: VGroup とグループ化](06-コンテナ-VGroup-とグループ化.md)
