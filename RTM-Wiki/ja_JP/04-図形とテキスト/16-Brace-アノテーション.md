# Brace アノテーション

「オブジェクトの横にブレースとキャプションを描く」ためのアノテーションファミリー: `mobject/svg/brace.py` で定義されています; マニュアルのエントリは `BraceText` です (`BraceWithText` は存在しません)。クラスごとに1つのサンプルがあり、各サンプルはそのクラスの**設定可能なパラメータ**を一度に変更しています。

> **`get_text` / `get_tex` の kwargs は `put_at_tip` にのみ渡されます**: `Brace.get_text(*text, **kwargs)` 内では、`**kwargs` はすべて `put_at_tip(mob, **kwargs)` に渡されます (最終的に `mob.next_to(..., **kwargs)` になります)。そのため `get_text("x", font_size=20)` / `get_tex("x", font_size=20)` は `TypeError: Mobject.next_to got an unexpected keyword argument 'font_size'` を発生させます。
> フォントサイズ/色は**オブジェクトを取得した後**に設定する必要があります: `lbl = br.get_text("x"); lbl.scale(0.6).set_color(GREY)`; `buff` や `aligned_edge` などの `next_to` のパラメータのみ直接渡せます。

## パラメータ

### `Brace`

```python
def __init__(self, mobject: Mobject, direction: Vector3DLike = DOWN, buff: float = 0.2, sharpness: float = 2, stroke_width: float = 0, fill_opacity: float = 1.0, background_stroke_width: float = 0, background_stroke_color: ParsableManimColor = BLACK, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `mobject` | `Mobject` | 必須 | アノテーション対象のオブジェクト (ブレースは自動的にその位置と長さを取ります) |
| `direction` | `array-like` | `DOWN` | ブレースの向き; サンプルでは `DOWN`/`UP`/`LEFT`/`RIGHT` の4方向すべてを描画します |
| `buff` | `float` | `0.2` | オブジェクトからの間隔; サンプルでは `0.9` と既定値を比較します |
| `sharpness` | `float` | `2` | 角の鋭さ; サンプルでは `6` を使用します (より鋭い先端、より急な遷移) |
| `stroke_width` | `float` | `0` | ストロークの幅; サンプルでは `2` を使用します |
| `fill_opacity` | `float` | `1.0` | 塗りの不透明度; サンプルでは `0.5` を使用します |
| `background_stroke_width` | `float` | `0` | 背景ストロークの幅; サンプルでは `10` を使用します (太い外側のリング) |
| `background_stroke_color` | `ManimColor` | `BLACK` | 背景ストロークの色; サンプルでは `RED` を使用します |

メソッド: `get_text(*text, **kwargs)` (先端に `Tex` を配置して返します), `get_tex(*tex, **kwargs)` (同様ですが `MathTex` を使います), `put_at_tip(mob, use_next_to=True, **kwargs)`, `get_tip()` (先端の座標), `get_direction()` (向きベクトル)。

#### サンプル: 4方向 / `buff` + `sharpness` / ストロークと塗り / 5つのメソッド

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("16-Brace", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— direction: ブレースがオブジェクトのどの側にあるか ——
        group = VGroup()
        for i, (d, name) in enumerate([(DOWN, "DOWN"), (UP, "UP"), (LEFT, "LEFT"), (RIGHT, "RIGHT")]):   # "direction" パラメータ
            sq = Square(side_length=1.2, color=BLUE).move_to([-4.8 + i * 3.2, 1.1, 0])
            br = Brace(sq, direction=d, color=GREEN)   # "mobject / direction" パラメータ
            lbl = br.get_text(name, buff=0.06)   # "get_text" メソッド: kwargs は put_at_tip (つまり next_to の buff) にのみ渡される
            lbl.scale(0.55).set_color(GREY_B)   # Tex のフォントサイズ/色は後で設定する必要がある (get_text はそれらの kwargs を受け取らない)
            group.add(sq, br, lbl)
            win.play(Create(sq), GrowFromCenter(br), FadeIn(lbl), run_time=0.45)   # 4方向が次々に現れる
        win.play(FadeOut(group), run_time=0.3)

        # —— buff / sharpness: オブジェクトからの間隔、角の鋭さ ——
        sq2 = Square(side_length=1.4, color=BLUE).move_to([-2.0, 0.6, 0])
        br2 = Brace(sq2, direction=DOWN, buff=0.9, sharpness=6, color=ORANGE)   # "buff / sharpness" パラメータ
        lbl2 = br2.get_text("buff=0.9  sharpness=6")   # "get_text" メソッド
        lbl2.scale(0.6).set_color(GREY_B)
        win.play(Create(sq2), GrowFromCenter(br2), FadeIn(lbl2), run_time=0.6)
        win.play(FadeOut(sq2), FadeOut(br2), FadeOut(lbl2), run_time=0.25)

        # —— stroke_width / fill_opacity / background_stroke_width / background_stroke_color ——
        ln = Line(LEFT * 2.2, RIGHT * 2.2, color=BLUE)
        br3 = Brace(ln, direction=DOWN, stroke_width=2, fill_opacity=0.5,
                    background_stroke_width=10, background_stroke_color=RED)   # "stroke_width / fill_opacity / background_*" パラメータ
        lbl3 = br3.get_text("stroke 2 - fill 0.5 - bg 10 - RED")   # "get_text" メソッド (Tex は数学モード: 文字列にアンダースコアを入れない)
        lbl3.scale(0.5).set_color(GREY_B)
        win.play(Create(ln), GrowFromCenter(br3), FadeIn(lbl3), run_time=0.7)
        win.play(FadeOut(ln), FadeOut(lbl3), run_time=0.25)

        # —— methods: get_tex / put_at_tip / get_tip / get_direction ——
        lbl4 = br3.get_tex(r"x^2+y^2=r^2")   # "get_tex" メソッド: MathTex ラベルに切り替える
        lbl4.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl4), run_time=0.4)
        tip = br3.get_tip()   # "get_tip()" メソッド: 先端の座標を取得
        dot = Dot(tip, color=YELLOW, radius=0.07)
        dirn = br3.get_direction()   # "get_direction()" メソッド: 向きベクトルを取得
        cap = Text("tip + direction = (%d, %d)" % (round(dirn[0]), round(dirn[1])),
                   font_size=20, color=GREY_B).next_to(lbl4, DOWN, buff=0.25)
        win.play(FadeIn(dot), FadeIn(cap), run_time=0.4)
        win.play(FadeOut(lbl4), run_time=0.25)   # 先端のラベルと get_tex のラベルは位置が重なる; 先に古い方を取り除く
        tag = Text("put_at_tip", font_size=22, color=PURPLE)
        br3.put_at_tip(tag)   # "put_at_tip(mob)" メソッド: オブジェクトを先端に配置
        win.play(FadeIn(tag), run_time=0.4)
        win.play(Wait(0.4))   # 結果を見るために少し止める
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル2: BraceText —— ブレース + 通常のテキストを一括で ==========
```

このコードの動作: 4つのセクション。

- 最初のセクションでは、4つの `direction` それぞれについて同じ正方形にブレースを描き、`get_text` で各ブレースに方向名を書きます。
- 2番目では `buff` を0.9に、`sharpness` を6に引き上げます。ブレースは明らかに遠くなり、先端はより鋭くなります。
- 3番目では水平線にブレースを追加し、`stroke_width` (2)、`fill_opacity` (0.5)、`background_stroke_width` (10)、`background_stroke_color` (RED) を同時に変更します。
- 最後のセクションではメソッドを実演します: 数式ラベルのための `get_tex`、先端座標を取得して黄色いドットを描く `get_tip()`、向きベクトルを読み取りとして出力する `get_direction()`、そして別のオブジェクトを先端に配置する `put_at_tip()`。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-brace.mp4" controls width="560"></video>

> 注意: `sharpness` が小さすぎる場合 (例: 1)、先端が鈍くなり弧のように見えます。`background_stroke_*` はブレースの**外側**のリングに太い境界線を描きます (`stroke_width` は内側のリング)。そのため2つのレイヤーは異なる色にできます。

### `BraceText`

```python
def __init__(self, obj: Mobject, text: str, label_constructor: type[SingleStringMathTex | Text] = Text, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `obj` | `Mobject` | 必須 | アノテーション対象のオブジェクト |
| `text` | `str \| Mobject` | 必須 | アノテーションテキスト |
| `label_constructor` | `class` | `Text` | テキスト描画クラス; サンプルでは比較のために `MathTex` に切り替えます (`MathTex` は LaTeX を経由するため数式がよりきれいです) |
| `brace_direction` | `array-like` | `DOWN` | ブレースの向き; サンプルでは `RIGHT` / `UP` を使用します |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | ラベルのフォントサイズ; サンプルでは `24` / `60` を使用します |
| `buff` | `float` | `0.2` | ブレースとオブジェクトの間隔; サンプルでは `0.7` を使用します |
| `brace_config` | `dict \| None` | `None` | 内部の `Brace` に渡すスタイル; サンプルでは `{"color": ORANGE}` を使用します |

これは `BraceLabel` の `Text` バージョンです: 「ブレース + 通常のテキスト」を一度に構築し、テキストは自動的に先端のすぐ外側に配置されます。

#### サンプル: 既定 / `MathTex` への切り替え / 方向 + 間隔 + スタイル / 大きいフォント

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceTextDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("16-BraceText", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— 既定: label_constructor=Text、ブレースは下側 ——
        sq = Square(side_length=1.6, color=BLUE).move_to([-3.4, 0.9, 0])
        bt = BraceText(sq, "square", font_size=28)   # "obj / text" パラメータ
        win.play(Create(sq), GrowFromCenter(bt), run_time=0.6)   # テキストは自動的に先端のすぐ外側に配置される

        # —— label_constructor: ラベルを MathTex に切り替える ——
        sq2 = Square(side_length=1.6, color=TEAL).move_to([0.6, 0.9, 0])
        bt2 = BraceText(sq2, r"a^2", label_constructor=MathTex, font_size=40)   # "label_constructor" パラメータ
        win.play(Create(sq2), GrowFromCenter(bt2), run_time=0.6)

        # —— brace_direction / buff / brace_config: 方向、間隔、ブレースのスタイル ——
        sq3 = Square(side_length=1.6, color=GOLD).move_to([-3.4, -1.6, 0])
        bt3 = BraceText(sq3, "buff & config", brace_direction=RIGHT, font_size=24,
                        buff=0.7, brace_config={"color": ORANGE})   # "brace_direction / buff / brace_config" パラメータ
        win.play(Create(sq3), GrowFromCenter(bt3), run_time=0.7)

        # —— ブレースを上に、より大きなフォントで ——
        sq4 = Square(side_length=1.6, color=PURPLE).move_to([2.8, -2.2, 0])
        bt4 = BraceText(sq4, "font_size=32", brace_direction=UP, font_size=32)   # "font_size" パラメータ
        win.play(Create(sq4), GrowFromCenter(bt4), run_time=0.7)
        win.play(Wait(0.5))   # 結果を見るために少し止める
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル3: BraceLabel —— 既定の MathTex ラベル + 4つのメソッド =======
```

このコードの動作: それぞれに `BraceText` を持つ4つの正方形。

- 1つ目は既定: `Text` ラベル、ブレースは下。
- 2つ目は `label_constructor` を `MathTex` に切り替え、`a^2` を指定。
- 3つ目は `brace_direction=RIGHT`、`buff=0.7`、`brace_config={"color": ORANGE}` に切り替え。
- 4つ目は `font_size` を60に上げ、ブレースを上向きに。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracetext.mp4" controls width="560"></video>

> 注意: `BraceText` の `**kwargs` は `BraceLabel` に渡されるため、`BraceLabel` のすべてのパラメータ (`brace_direction`、`font_size`、`buff`、`brace_config`) がここで利用可能です。

### `BraceLabel`

```python
def __init__(self, obj: Mobject, text: str, brace_direction: Vector3DLike = DOWN, label_constructor: type[SingleStringMathTex | Text] = MathTex, font_size: float = DEFAULT_FONT_SIZE, buff: float = 0.2, brace_config: dict | None = None, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `obj` | `Mobject` | 必須 | アノテーション対象のオブジェクト |
| `text` | `str \| Mobject` | 必須 | ラベルの内容 (文字列は LaTeX を経由するため、既定では数式を直接書けます) |
| `brace_direction` | `array-like` | `DOWN` | ブレースの向き; サンプルでは `LEFT` を使用します |
| `label_constructor` | `class` | `MathTex` | ラベル描画クラス (`BraceText` はこれを `Text` に切り替えたものです) |
| `font_size` | `float` | `DEFAULT_FONT_SIZE` | ラベルのフォントサイズ; サンプルでは `30` を使用します |
| `buff` | `float` | `0.2` | 間隔 |
| `brace_config` | `dict \| None` | `None` | ブレースのスタイル; サンプルでは `{"color": TEAL}` を使用します |

メソッド: `creation_anim(label_anim=FadeIn, brace_anim=GrowFromCenter)` (ブレースとラベルを同時に表示するアニメーショングループ), `change_label(*text)` (ラベルのみ変更), `change_brace_label(obj, *text)` (オブジェクトとラベルを変更), `shift_brace(obj)` (ブレースをオブジェクトに再アタッチ)。

#### サンプル: 既定 / `creation_anim` / `change_label` / `shift_brace` / `change_brace_label`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceLabelDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("16-BraceLabel", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— 既定: label_constructor=MathTex ——
        sq = Square(side_length=2.0, color=BLUE).move_to([0, 0.6, 0])
        bl = BraceLabel(sq, r"2 \times 2")   # "obj / text" パラメータ
        win.play(Create(sq), bl.creation_anim(), run_time=0.6)   # "creation_anim" メソッド

        # —— change_label: ラベルテキストを入れ替える ——
        old_label = bl.label   # 登場アニメーションは古いラベルをシーンに別々に追加する: ラベル変更時にはそれも取り除く
        bl.change_label(r"\sqrt{2}")   # "change_label(*text)" メソッド
        win.play(FadeOut(old_label), FadeIn(bl.label), run_time=0.5)

        # —— shift_brace: ブレースを反対側に移動 (テキストも追従) ——
        bl2 = BraceLabel(sq, "LEFT", brace_direction=LEFT, font_size=30,
                         brace_config={"color": TEAL})   # "brace_direction / font_size / brace_config" パラメータ
        bl.shift_brace(sq)   # "shift_brace(obj)" メソッド: オブジェクトに再アタッチ
        win.play(GrowFromCenter(bl2), run_time=0.6)   # 比較用に左側にもう1つ

        # —— change_brace_label: オブジェクトとラベルを変更 ——
        sq2 = Square(side_length=1.4, color=GREEN).move_to([-4.4, -2.0, 0])
        bl2.change_brace_label(sq2, "moved")   # "change_brace_label(obj, *text)" メソッド
        win.play(Create(sq2), run_time=0.5)
        win.play(Wait(0.5))   # 結果を見るために少し止める
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル4: BraceBetweenPoints —— 2点間の距離をマークする
```

このコードの動作: 正方形に既定の `BraceLabel` (数式ラベル `2 \times 2`) を付け、`creation_anim()` で直接表示し、その後3つのメソッドを順に実演します。

- `change_label(r"\sqrt{2}")` でテキストを入れ替えます。
- 比較のために、ティール色のブレースで左向きの別インスタンスを構築し、その間に `shift_brace(sq)` を一度呼んで「オブジェクトへの再アタッチ」を実演します。
- 最後にラベルインスタンスを `change_brace_label(sq2, "moved")` で別の緑の正方形に移動します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracelabel.mp4" controls width="560"></video>

> 注意: `change_label` / `change_brace_label` / `shift_brace` はすべて**オブジェクトを即座に変更**します (アニメーションではありません)。プロセスを見るには、`win.play(bl.creation_anim())` を続けて実行するか、`bl.label` に対して `Write`/`Transform` を個別に行ってください。

### `BraceBetweenPoints`

```python
def __init__(self, point_1: Point3DLike, point_2: Point3DLike, direction: Vector3DLike = ORIGIN, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `point_1` | `array-like` | 必須 | 端点1 |
| `point_2` | `array-like` | 必須 | 端点2 |
| `direction` | `array-like` | `ORIGIN` | 向き (`ORIGIN` の場合、接続線に垂直な方向を自動的に取ります); サンプルでは `DOWN` / `UP` / `LEFT` を使用します |

Mobject に依存せず、2点間に直接ブレースを描きます。「2点間の距離 / ある区間」のアノテーションに便利です。`get_text` / `get_tex` でラベル付けも同様に可能です。

#### サンプル: 水平 `DOWN`/`UP` + 数式ラベル + 垂直 `LEFT`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BraceBetweenDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("16-BraceBetweenPoints", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— direction=DOWN: 2つの水平な点の下に ——
        a, b = LEFT * 4.0 + UP * 1.4, RIGHT * 1.0 + UP * 1.4
        d1 = Dot(a, color=BLUE)
        d2 = Dot(b, color=BLUE)
        bb = BraceBetweenPoints(a, b, direction=DOWN, color=GREEN)   # "point_1 / point_2 / direction" パラメータ
        lbl = bb.get_text("distance")   # "get_text" メソッド
        lbl.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(d1), FadeIn(d2), GrowFromCenter(bb), FadeIn(lbl), run_time=0.7)

        # —— direction=UP: 同じ2点の上に ——
        bb2 = BraceBetweenPoints(a, b, direction=UP, color=ORANGE)   # パラメータを UP に切り替え
        win.play(GrowFromCenter(bb2), run_time=0.5)

        # —— get_tex: 数式をラベルとして使用; 同じオブジェクトにラベルを付けるだけでよい ——
        lbl2 = bb2.get_tex(r"\Delta x")   # "get_tex" メソッド
        lbl2.scale(0.7).set_color(TEAL)
        win.play(FadeIn(lbl2), run_time=0.5)

        # —— 2つの垂直な点 + LEFT 方向 ——
        c, d = LEFT * 1.0 + DOWN * 2.4, LEFT * 1.0 + UP * 0.4
        bb3 = BraceBetweenPoints(c, d, direction=LEFT, color=PURPLE)
        lbl3 = bb3.get_text("dy")
        lbl3.scale(0.6).set_color(GREY_B)
        win.play(FadeIn(Dot(c, color=YELLOW)), FadeIn(Dot(d, color=YELLOW)),
                 GrowFromCenter(bb3), FadeIn(lbl3), run_time=0.7)
        win.play(Wait(0.5))   # 結果を見るために少し止める
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル5: ArcBrace —— 曲線ブレース ===============================
```

このコードの動作: 左右に配置された2つの青い点の間に、3つの方向それぞれについてブレースを描きます。

- まず下側 (`direction=DOWN`)、`get_text("distance")` でラベル付け。
- 次に同じ2点の上に (`direction=UP`)、`get_tex(r"\Delta x")` に切り替え。
- 最後に、垂直に配置された2点の左側に `direction=LEFT` で、`dy` とラベル付け。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-bracebetween.mp4" controls width="560"></video>

> 注意: `direction` が `ORIGIN` (既定) の場合、ブレースは「接続線に垂直な」方向を自動的に見つけますが、線自体が斜めの場合、方向を指定するよりも直感的でない結果になることがあります。斜めの線の場合は明示的に `UP`/`DOWN` を与える方が良いです。

### `ArcBrace`

```python
def __init__(self, arc: Arc | None = None, direction: Vector3DLike = RIGHT, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `arc` | `Arc \| None` | `None` | アノテーション対象の弧; `None` の場合**単位円**を使用します (サンプルの最後のセクションで実演) |
| `direction` | `array-like` | `RIGHT` | ブレースの向き (弧の外側/内側); サンプルでは `RIGHT` / `LEFT` を使用します |

弧に沿って描かれる曲線ブレースで、角度や弧の区間のアノテーションに使用します。`get_text` でラベル付けも同様に可能です。

#### サンプル: `RIGHT`/`LEFT` の2方向 + カスタム弧 + `arc=None`

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Brace, BraceText, BraceLabel, BraceBetweenPoints, ArcBrace,
    Square, Line, Dot, Text, Arc, VGroup, MathTex, DEGREES,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, GrowFromCenter, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ArcBraceDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("16-ArcBrace", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— 弧にブレースを追加: direction=RIGHT ——
        arc = Arc(radius=1.4, start_angle=0, angle=90 * DEGREES, color=BLUE).move_to([-3.2, 0.4, 0])
        ab = ArcBrace(arc, direction=RIGHT, color=ORANGE)   # "arc / direction" パラメータ
        win.play(Create(arc), GrowFromCenter(ab), run_time=0.7)

        # —— direction=LEFT: 弧の反対側に振れる ——
        ab2 = ArcBrace(arc, direction=LEFT, color=TEAL)   # パラメータを LEFT に切り替え
        win.play(GrowFromCenter(ab2), run_time=0.5)

        # —— 独自の弧: より大きな弧 + ラベル ——
        arc2 = Arc(radius=1.4, start_angle=90 * DEGREES, angle=90 * DEGREES, color=GREEN).move_to([3.2, 0.4, 0])
        ab3 = ArcBrace(arc2, direction=RIGHT, color=PURPLE)
        lbl = ab3.get_text("90 deg")   # "get_text" メソッド
        lbl.scale(0.6).set_color(GREY_B)
        win.play(Create(arc2), GrowFromCenter(ab3), FadeIn(lbl), run_time=0.7)

        # —— arc=None: 既定では単位円 ——
        ab4 = ArcBrace(direction=RIGHT, color=RED).move_to([0, -2.2, 0])   # "arc=None" パラメータ
        cap = Text("arc=None (unit circle)", font_size=20, color=GREY_B).next_to(ab4, DOWN, buff=0.35)
        win.play(GrowFromCenter(ab4), FadeIn(cap), run_time=0.7)
        win.play(Wait(0.5))   # 結果を見るために少し止める
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 3つのブロック。

- 左側の90°の弧にブレースを追加し (`direction=RIGHT`)、次に同じ弧に `direction=LEFT` のブレースを追加して比較します。
- 右側では別の90°の弧を描き、ブレースを付け、`get_text("90 deg")` で角度をラベル付けします。
- 最後に `arc` に何も渡さず、単位円に沿ったブレースを得て、`arc=None (unit circle)` とラベル付けします。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/16-Braces-arcbrace.mp4" controls width="560"></video>

> 注意: `ArcBrace` のブレースの半径は弧に追従するため、弧が短いほどブレースは平らになります。角度をアノテーションする場合、通常は `direction` を弧の外側に設定します (既定の `RIGHT` は外向きです)。

---

関連: [角度と吹き出しボックス](04-角度とコールアウトボックス-1-角度とハイライトボックス.md) · [ラベル付きアノテーション](04b-角度-吹き出しボックス-2-ラベル付き注釈.md) · [画像とSVG](15-画像とSVG.md)
