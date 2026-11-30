# 数値と変数

数値表示、カウンター、「変数 = 値」の方程式組版はすべて `mobject/text/numbers.py` に存在します。多くの場合、`ValueTracker`（アニメーション可能な数値。マニュアルの別セクションで扱います）と `set_value()` 更新を組み合わせて駆動されます。

4つのクラス、各1サンプル。各サンプルは、そのクラスの**変更可能なパラメータ**をそれぞれ1回ずつ変更します。

> **`Integer` と `DecimalNumber` は同じパラメータで、2つのデフォルトが異なるだけです**：`Integer` は `num_decimal_places=0` のショートカット版で、他のパラメータはすべて共有されています。
> `show_ellipsis=True` は「数値が丸めによって切り捨てられる」ときに `...` を付加します（例：小数点以下2桁の `3.14159` → `3.14...`）。
>
> **RTM固有：`TextDecimalNumber`**（`real_time_manim/animations/text.py`、`class TextDecimalNumber(Text)`）— `Text` で描画される同等の表示クラスで、**LaTeXが不要**です。TeX に依存しないシーン向けです。
> `DecimalNumber` の**代替ではありません**：`unit`/`edge_to_fix` などのパラメータがなく、コンストラクタのパラメータは `number`/`font_size`/`font`/`num_decimal_places` のみです。
> ManimCE 0.21 には**このクラスは存在しません**。RTMのみが提供します。

## パラメータ

### `DecimalNumber`

```python
def __init__(self, number: float = 0, num_decimal_places: int = 2, mob_class: type[SingleStringMathTex] = MathTex, include_sign: bool = False, group_with_commas: bool = True, digit_buff_per_font_unit: float = 0.001, show_ellipsis: bool = False, unit: str | None = None, unit_buff_per_font_unit: float = 0, include_background_rectangle: bool = False, edge_to_fix: Vector3DLike = LEFT, font_size: float = 48, stroke_width: float = 0, fill_opacity: float = 1.0, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `number` | `int \| float` | `0` | 初期値（サンプルでは `3.14159` / `1234567.89` / `-42` を使用） |
| `num_decimal_places` | `int` | `2` | 小数点以下の桁数。サンプルでは 2 / 5 / 0 を試します |
| `mob_class` | `class` | `MathTex` | 数値を描画するクラス。サンプルでは `Text` に切り替えます（LaTeX不要） |
| `include_sign` | `bool` | `False` | 正の数にも `+` 符号を表示するかどうか |
| `group_with_commas` | `bool` | `True` | 桁区切り（`1,234,567.89`）。サンプルでは `True`/`False` を比較します |
| `digit_buff_per_font_unit` | `float` | `0.001` | 桁間隔係数（フォントサイズに比例）。サンプルの `0.06` は明確に広げます |
| `show_ellipsis` | `bool` | `False` | 数値が丸めによって切り捨てられるときに `...` を付加します |
| `unit` | `str \| None` | `None` | 単位サフィックス（文字列はLaTeXを通ります。サンプルでは `r"\pi"` を使用） |
| `unit_buff_per_font_unit` | `float` | `0` | 単位と数値の間の間隔。サンプルでは `0.02` を使用 |
| `include_background_rectangle` | `bool` | `False` | 独自の背景矩形（込み入ったシーンで読みやすさを向上） |
| `edge_to_fix` | `array-like` | `LEFT` | 値が変わるときに固定される端（左/右揃えで、数値が「ジッター」しないように） |
| `font_size` | `float` | `48` | フォントサイズ |
| `stroke_width` | `float` | `0` | ストローク幅 |
| `fill_opacity` | `float` | `1.0` | 不透明度 |

メソッド：`set_value(number)`、`get_value()`、`increment_value(delta_t=1)`。`font_size` は読み書き可能な属性です。一部のリファレンスに現れる `digit_to_depth` と `show_tractable_zeros` は、**現在のソースには存在しません**。

#### サンプル：13個のコンストラクタパラメータ＋3つのメソッドを巡回

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class DecimalNumberDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("12-DecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く
        caps = VGroup()   # このセクションのすべてのキャプション：セクションが変わると数値と一緒にフェードアウトして、重ならないようにする
        def c(text, mob, buff=0.3):
            m = cap(text, mob, buff)
            caps.add(m)
            return m

        # —— デフォルトの小数点以下2桁 / より長い num_decimal_places / 切り捨てを示す show_ellipsis ——
        d1 = DecimalNumber(3.14159).move_to([-5.2, 2.0, 0])   # "number" パラメータ
        d2 = DecimalNumber(3.14159, num_decimal_places=5).move_to([-2.2, 2.0, 0])   # "num_decimal_places" パラメータ
        d3 = DecimalNumber(3.14159, num_decimal_places=2, show_ellipsis=True).move_to([1.2, 2.0, 0])   # "show_ellipsis" パラメータ
        win.play(Write(d1), FadeIn(c("default 2 places", d1)), run_time=0.5)
        win.play(Write(d2), FadeIn(c("num_decimal_places=5", d2)), run_time=0.5)
        win.play(Write(d3), FadeIn(c("show_ellipsis=True", d3)), run_time=0.5)

        # —— include_sign / group_with_commas：符号と桁区切り ——
        d4 = DecimalNumber(3.14, include_sign=True).move_to([-5.2, 0.6, 0])   # "include_sign" パラメータ
        d5 = DecimalNumber(1234567.89, group_with_commas=True).move_to([-2.0, 0.6, 0])   # "group_with_commas=True" パラメータ
        d6 = DecimalNumber(1234567.89, group_with_commas=False).move_to([2.0, 0.6, 0])
        win.play(Write(d4), FadeIn(c("include_sign=True", d4)), run_time=0.5)
        win.play(Write(d5), FadeIn(c("commas=True", d5)), run_time=0.5)
        win.play(Write(d6), FadeIn(c("commas=False", d6)), run_time=0.5)

        # —— digit_buff_per_font_unit / unit + unit_buff_per_font_unit ——
        d7 = DecimalNumber(2024, num_decimal_places=0, digit_buff_per_font_unit=0.06,
                           font_size=60).move_to([-5.0, -1.0, 0])   # "digit_buff_per_font_unit / font_size" パラメータ
        d8 = DecimalNumber(3.14, unit=r"\pi", unit_buff_per_font_unit=0.02).move_to([-1.6, -1.0, 0])   # "unit / unit_buff_per_font_unit" パラメータ
        win.play(Write(d7), FadeIn(c("digit_buff=0.06", d7)), run_time=0.5)
        win.play(Write(d8), FadeIn(c("unit=pi", d8)), run_time=0.5)

        # —— mob_class / include_background_rectangle / stroke_width / fill_opacity ——
        d9 = DecimalNumber(42, num_decimal_places=0, mob_class=Text).move_to([2.0, -1.0, 0])   # "mob_class" パラメータ
        d10 = DecimalNumber(7, num_decimal_places=0, include_background_rectangle=True,
                            stroke_width=2, fill_opacity=0.6,
                            color=ORANGE).move_to([4.6, -1.0, 0])   # "include_background_rectangle / stroke_width / fill_opacity" パラメータ
        win.play(Write(d9), FadeIn(c("mob_class=Text", d9)), run_time=0.5)
        win.play(Write(d10), FadeIn(c("bg rect + stroke + fill", d10)), run_time=0.5)
        win.play(FadeOut(VGroup(d1, d2, d3, d4, d5, d6, d7, d8, d9, d10)), FadeOut(caps), run_time=0.4)

        # —— edge_to_fix：値が変わるときに固定される端（数値が「ジッター」しない） ——
        left = DecimalNumber(9.99, edge_to_fix=LEFT, font_size=60).move_to([-3.2, 1.4, 0])   # "edge_to_fix=LEFT" パラメータ
        right = DecimalNumber(9.99, edge_to_fix=RIGHT, font_size=60).move_to([1.6, 1.4, 0]).align_to([1.6, 0, 0], RIGHT)
        win.play(Write(left), Write(right),
                 FadeIn(cap("edge_to_fix=LEFT", left)), FadeIn(cap("edge_to_fix=RIGHT", right)), run_time=0.6)
        left.set_value(100.0)   # "set_value(number)" メソッド
        right.set_value(100.0)
        win.play(Write(left), Write(right), run_time=0.6)   # どちらの端が動かなかったかを確認

        # —— get_value / increment_value ——
        n = DecimalNumber(5, num_decimal_places=0, font_size=60).move_to([-1.0, -1.6, 0])
        c7 = cap("get_value()=%s" % n.get_value(), n)
        win.play(FadeIn(n), FadeIn(c7), run_time=0.5)   # "get_value()" メソッド
        n.increment_value(3)   # "increment_value(delta_t)" メソッド
        c7.become(cap("increment_value(3) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        n.increment_value(-1)
        c7.become(cap("increment_value(-1) -> %s" % n.get_value(), n))
        win.play(Write(n), run_time=0.5)
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2：Integer —— 整数カウンター =============================
```

このコードの動作：セクションごとに `DecimalNumber` のパラメータとメソッドを順番に見ていきます。

- 上半分ではまず4つの数値を配置します：デフォルトの2桁、`num_decimal_places=5`、`show_ellipsis=True`、`include_sign=True`。
- 次の行では桁区切りのオンとオフに加えて、`digit_buff_per_font_unit` と `unit`+`unit_buff_per_font_unit` を配置します。
- その後、1つの数値が `mob_class=Text` で描画され、別の数値が背景矩形とストローク・塗りを取得します。
- それから別のブロックで `edge_to_fix=LEFT` と `RIGHT` を比較します：両方とも `9.99` から `100.0` に変化し、左揃えのものは左端が、右揃えのものは右端が固定されることがわかります。
- 最後に `get_value()` が読み取り値を表示し、`increment_value(3)` / `increment_value(-1)` が数値を連続して2回ジャンプさせます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-decimal.mp4" controls width="560"></video>

> 注意：
>
> - `edge_to_fix` は**値が長くなったり短くなったり**したときにのみ効果を示します（`9.99 → 100.0`）。長さが変わらない場合は、どちらの端も動きません。
> - `set_value`/`increment_value` は**オブジェクトを即座に変更します**。変更をアニメーションするには、アップデータ付きの `ValueTracker` を使用します（次のサンプルを参照）。

### `Integer`

```python
def __init__(self, number: int = 0, num_decimal_places: int = 0, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `number` | `int` | `0` | 初期整数 |
| `num_decimal_places` | `int` | `0` | 小数点以下の桁数（整数版では0に固定。サンプルでは `DecimalNumber(5, num_decimal_places=2)` と並べて表示します） |
| その他 | — | — | `DecimalNumber` の全パラメータ（サンプルでは `font_size`、`color`、`include_sign` を使用） |

メソッド：`get_value()`（`DecimalNumber` から継承）。

#### サンプル：デフォルト / 負の数 / `include_sign` / 小数版との比較 / `ValueTracker` でカウント

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class IntegerDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("12-Integer", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く

        # —— デフォルト num_decimal_places=0：小数点なし ——
        i1 = Integer(7).move_to([-5.0, 1.8, 0])   # "number" パラメータ
        i2 = Integer(-42, font_size=60).move_to([-2.4, 1.8, 0])
        i3 = Integer(2024, include_sign=True).move_to([1.4, 1.8, 0])   # 他のパラメータは DecimalNumber と共有
        win.play(Write(i1), FadeIn(cap("Integer(7)", i1)), run_time=0.5)
        win.play(Write(i2), FadeIn(cap("Integer(-42)", i2)), run_time=0.5)
        win.play(Write(i3), FadeIn(cap("include_sign=True", i3)), run_time=0.5)

        # —— num_decimal_places は整数版では0でなければならない（2を書くと小数点が出る） ——
        i4 = Integer(5, num_decimal_places=0).move_to([-4.2, -0.2, 0])   # "num_decimal_places" パラメータ
        i5 = DecimalNumber(5, num_decimal_places=2).move_to([-1.6, -0.2, 0])
        win.play(Write(i4), Write(i5),
                 FadeIn(cap("Integer vs DecimalNumber", i4)), run_time=0.6)

        # —— ValueTracker とペアにして「カウントアップ」：アップデータ内で set_value ——
        t = ValueTracker(0)   # アニメーション可能な数値
        counter = Integer(0, font_size=72, color=TEAL).move_to([3.6, -0.6, 0])
        counter.add_updater(lambda m: m.set_value(int(t.get_value())))   # "set_value" メソッド
        win.play(FadeIn(counter), FadeIn(t), FadeIn(cap("tracker drives counter 0 -> 100", counter, buff=0.6)), run_time=0.6)
        win.play(t.animate.set_value(100), run_time=2.0)   # 数値が動き、表示が追従
        win.play(FadeIn(cap("get_value()=%s" % counter.get_value(), counter, buff=1.3)), run_time=0.4)   # "get_value()" メソッド
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル3：Variable —— "変数 = 値" ============================
```

このコードの動作：3つのブロックが順番に示されます。

- 最初に3つの静的な値：`Integer(7)`、`Integer(-42, font_size=60)`、`Integer(2024, include_sign=True)`。
- 次に `Integer(5)` と `DecimalNumber(5, num_decimal_places=2)` を並べて、「整数版」は小数点以下0桁であることを示します。
- 最後に `ValueTracker(0)` を `counter.add_updater(lambda m: m.set_value(int(t.get_value())))` に接続し、`t.animate.set_value(100)` がカウンターを0から100までカウントアップします。最後に `get_value()` が読み取り値として表示されます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-integer.mp4" controls width="560"></video>

> 注意：`set_value` は数値を期待するので、アップデータ内では表示したいものに応じて丸めるのが最善です（`int(...)`）。アップデータは毎フレーム実行されるので、その中で新しいオブジェクトを作成しないでください。ガベージが蓄積し続けます。

### `Variable`

```python
def __init__(self, var: float, label: str | Tex | MathTex | Text | SingleStringMathTex, var_type: type[DecimalNumber | Integer] = DecimalNumber, num_decimal_places: int = 2, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `var` | `int \| float` | 必須 | 変数の初期値 |
| `label` | `str \| Tex \| Text \| MathTex` | 必須 | 変数名。文字列は自動的に `MathTex` に変換されます（サンプルでは `"v"` と `r"{a}_{i}"` を指定）。`Text` も直接渡せます |
| `var_type` | `class` | `DecimalNumber` | 値を描画するクラス。サンプルでは `Integer` に切り替えます |
| `num_decimal_places` | `int` | `2` | 小数点以下の桁数。サンプルでは `4` を使用 |

`Variable`（`VGroup`）を返します。属性 `variable.label`（ラベル）、`variable.value`（値オブジェクト）、`variable.tracker`（`ValueTracker`）があり、`tracker.animate.set_value(x)` で表示値を更新します。

#### サンプル：デフォルト / 数式ラベル＋桁数 / `var_type=Integer` / `tracker` 更新 / 3つの属性

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class VariableDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("12-Variable", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く

        # —— デフォルト：var_type=DecimalNumber, num_decimal_places=2 ——
        v1 = Variable(2.5, "v").move_to([-4.4, 1.6, 0])   # "var / label" パラメータ
        win.play(Write(v1), FadeIn(cap('Variable(2.5, "v")', v1)), run_time=0.6)

        # —— num_decimal_places + 数式ラベル ——
        v2 = Variable(3.14159, r"{a}_{i}", num_decimal_places=4).move_to([-0.6, 1.6, 0])   # "label (LaTeX) / num_decimal_places" パラメータ
        win.play(Write(v2), FadeIn(cap("num_decimal_places=4", v2)), run_time=0.6)

        # —— var_type：値を Integer で描画。ラベルは Text として直接渡すことも可能 ——
        v3 = Variable(2024, Text("count", font_size=30), var_type=Integer).move_to([3.4, 1.6, 0])   # "var_type" パラメータ
        win.play(Write(v3), FadeIn(cap("var_type=Integer", v3)), run_time=0.6)

        # —— tracker：表示値をアニメーション ——
        win.play(v1.tracker.animate.set_value(8.75), run_time=1.2)   # "tracker" 属性：ValueTracker
        win.play(FadeIn(cap("v1.tracker.animate.set_value(8.75)", v1)), run_time=0.5)

        # —— 3つの属性：label / value / tracker ——
        info = VGroup(cap("label=%s" % type(v1.label).__name__, v1, buff=1.0),
                      cap("value=%s" % type(v1.value).__name__, v1, buff=1.5),
                      cap("tracker=%s" % type(v1.tracker).__name__, v1, buff=2.0))
        win.play(FadeIn(info), run_time=0.6)
        win.play(FadeIn(cap("value.get_value()=%s" % v1.value.get_value(), v1, buff=2.5)), run_time=0.5)
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル4：TextDecimalNumber —— LaTeXなしの数値（RTM固有） ==
```

このコードの動作：最初に3つの「変数 = 値」が並びます。

- `Variable(2.5, "v")`：デフォルトの小数点以下2桁、`MathTex` ラベル。
- `Variable(3.14159, r"{a}_{i}", num_decimal_places=4)`：LaTeXラベル＋小数点以下4桁。
- `Variable(2024, Text("count"), var_type=Integer)`：ラベルは直接 `Text` で指定され、値は整数として描画されます。

その後、`v1.tracker.animate.set_value(8.75)` が方程式内の値をアニメーションし、最後に3つの属性 `v1.label` / `v1.value` / `v1.tracker` の型と `value.get_value()` が読み取り値として表示されます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-variable.mp4" controls width="560"></video>

> 注意：アニメーションするのは**`tracker`**（`v.tracker.animate.set_value(...)`）であって、`value` ではありません。`v.value.set_value(...)` を直接呼び出すと、遷移なしで即座に変更されます。また、`Variable` のラベル文字列はLaTeXを通るので、`"{a}_{i}"` のようなものを直接書くことができます。

### `TextDecimalNumber` RTM固有

```python
def __init__(self, number: float = 0, font_size: float = 48, font: str = "Times New Roman", num_decimal_places: int = 2, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `number` | `float` | `0` | 初期値（`f"{number:.Nf}"` でフォーマットされ、`Text` に渡されます） |
| `font_size` | `float` | `48` | フォントサイズ（キャッシュキーの一部） |
| `font` | `str` | `"Times New Roman"` | フォント名（Pangoを通ります。サンプルでは `"Arial"` に切り替えます） |
| `num_decimal_places` | `int` | `2` | 小数点以下の桁数。サンプルでは2 / 4 / 0を1回ずつ試します |
| `**kwargs` | — | — | 残りは `Text` に渡されます（`color` など） |

**ManimCE 0.21にはこのクラスは存在しません**（`real_time_manim.animations.text` にのみ存在します）。`Text` のサブクラスであり、メソッド `set_value(number)` は内部の `_value_cache` 内のグリフを再利用するので、値の変更時に再組版を行いません。

必要なのは文字列なので、**数値のみを受け付けます**。`DecimalNumber` の `unit`/`edge_to_fix`/`include_sign` パラメータはありません。

#### サンプル：`number` / `num_decimal_places` / `font_size`+`font` / `tracker` で駆動 / 親クラス

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, DecimalNumber, Integer, Variable, ValueTracker,
    Text, MathTex, Square, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene
from real_time_manim.animations.text import TextDecimalNumber

class TextDecimalDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("12-TextDecimalNumber", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く

        # —— number / num_decimal_places：初期値と小数点以下の桁数 ——
        t1 = TextDecimalNumber(3.14159).move_to([-5.0, 1.6, 0])   # "number" パラメータ（デフォルトは小数点以下2桁）
        t2 = TextDecimalNumber(3.14159, num_decimal_places=4).move_to([-1.6, 1.6, 0])   # "num_decimal_places" パラメータ
        win.play(FadeIn(t1), FadeIn(cap("number=3.14159", t1)), run_time=0.5)
        win.play(FadeIn(t2), FadeIn(cap("num_decimal_places=4", t2)), run_time=0.5)

        # —— font_size / font：フォントサイズとフォント（どちらも Text で描画、LaTeX不要） ——
        t3 = TextDecimalNumber(2024, num_decimal_places=0, font_size=72,
                               font="Arial").move_to([-4.6, -0.6, 0])   # "font_size / font" パラメータ
        win.play(FadeIn(t3), FadeIn(cap('font_size=72 font="Arial"', t3)), run_time=0.5)

        # —— 値の変更：set_value は即座に変更。ValueTracker + アップデータのみがアニメーション ——
        t4 = TextDecimalNumber(0, num_decimal_places=1, font_size=60,
                               color=TEAL).move_to([1.6, -0.6, 0])
        tracker = ValueTracker(0)
        t4.add_updater(lambda m: m.set_value(tracker.get_value()))   # "set_value" メソッド
        win.play(FadeIn(t4), FadeIn(tracker), FadeIn(cap("tracker 0 -> 9.5", t4, buff=0.6)), run_time=0.6)
        win.play(tracker.animate.set_value(9.5), run_time=1.6)   # 数値が連続的に変化

        # —— 本当に Text である：すべての Text 属性が機能 ——
        t5 = TextDecimalNumber(12.5, num_decimal_places=1).move_to([4.4, 1.6, 0])
        win.play(FadeIn(t5), FadeIn(cap("parent = %s" % type(t5).__mro__[1].__name__, t5)), run_time=0.6)
        win.play(FadeIn(cap("accepts only number/font_size/font/num_decimal_places", t5, buff=0.8, size=16)), run_time=0.5)
        win.play(Wait(0.4))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作：4つのセクション。

- まず `TextDecimalNumber(3.14159)`（デフォルトの小数点以下2桁）と `num_decimal_places=4`（2桁多い）。
- 次に `font_size=72` と `font="Arial"` が一緒に指定され、フォントサイズとフォントの両方が変更でき、**LaTeXが不要**であることを示します。
- その後、`ValueTracker(0)` が `set_value` に接続され、数値が0から9.5まで連続的に変化します（内部的にはLaTeXを再コンパイルするのではなく、キャッシュされたグリフを交換するため、非常に軽量です）。
- 最後に親クラス名が画面に表示され、「`number/font_size/font/num_decimal_places` のみを受け付ける」というラベルが付けられます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/12-Numbers-and-Variables-textdecimal.mp4" controls width="560"></video>

> 注意：これは `DecimalNumber` の**代替ではありません**。`DecimalNumber` の数字はLaTeXを通り（数学フォント、`unit` を書け、`edge_to_fix` も可能）、一方これは通常のテキスト組版です。TeXのない環境で数値を表示するには適しています。「数学的な風味」の数値には `DecimalNumber` を使用してください。

---

関連：[LaTeX](09-LaTeX.md) · [Text](08-Text.md) · [Matrices](13-Matrices.md)