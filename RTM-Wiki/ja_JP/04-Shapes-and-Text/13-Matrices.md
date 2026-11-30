# 行列

2Dリストを括弧付きの行列として描画します（`mobject/matrix.py`）。括弧はLaTeXで、要素はデフォルトで`MathTex`で描画されます。各関数に1つのサンプルがあり、`Matrix`のサンプルは**そのすべてのコンストラクタ引数**を順に示します。

> **`font_size`は行列の引数ではありません**: `Matrix(..., font_size=40)` は `TypeError: Mobject.__init__() got an unexpected keyword argument 'font_size'` を発生させます（`**kwargs` は最終的に `Mobject.__init__` に渡されます）。
> 要素のフォントサイズを調整するには、`element_to_mobject_config={"font_size": …}` を使用してください。
> 要素が**数値**の場合、`element_to_mobject` を `Text`/`MathTex` に置き換えないでください（これらは文字列を要求し、`Text(1.2)` は `AttributeError: 'int' object has no attribute 'find'` を発生させます）。数値要素には `DecimalNumber`/`Integer` を使用してください。

## パラメータ

### `Matrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any] | Vector2DLike], v_buff: float = 0.8, h_buff: float = 1.3, bracket_h_buff: float = MED_SMALL_BUFF, bracket_v_buff: float = MED_SMALL_BUFF, add_background_rectangles_to_entries: bool = False, include_background_rectangle: bool = False, element_to_mobject: type[VMobject] | Callable[..., VMobject] = MathTex, element_to_mobject_config: dict = {}, element_alignment_corner: Vector3DLike = DR, left_bracket: str = "[", right_bracket: str = "]", stretch_brackets: bool = True, bracket_config: dict = {}, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 必須 | 2Dデータ。要素は文字列（デフォルトで`MathTex`で描画）または数値で与えられます。 |
| `v_buff` | `float` | `0.8` | 行間隔。サンプルの`1.6`は比較のために間隔を広げます。 |
| `h_buff` | `float` | `1.3` | 列間隔。サンプルでは`2.6`を使用します。 |
| `bracket_h_buff` | `float` | `MED_SMALL_BUFF` (0.25) | 括弧と内容の間の**水平**間隔。サンプルでは`0.8`を使用します。 |
| `bracket_v_buff` | `float` | `MED_SMALL_BUFF` | 括弧と内容の間の**垂直**間隔。サンプルでは`0.7`を使用します。 |
| `add_background_rectangles_to_entries` | `bool` | `False` | **各要素**に背景ブロックを追加してパディングします。 |
| `include_background_rectangle` | `bool` | `False` | **行列全体**に背景を追加してパディングします。 |
| `element_to_mobject` | `class`/`callable` | `MathTex` | 要素描画クラス。行列の要素が**数値**の場合、数値を受け付けるクラス（`DecimalNumber`/`Integer`）を使用してください。 |
| `element_to_mobject_config` | `dict` | `{}` | 要素描画クラスに渡される設定（例: `{"font_size": 40}`）。 |
| `element_alignment_corner` | `array-like` | `DR` | セル内での要素の位置合わせコーナー。サンプルでは`UL`をデフォルトの`DR`と比較します。 |
| `left_bracket` | `str` | `"["` | 左括弧の形。サンプルでは`"("`と`r"\langle"`に切り替えます。 |
| `right_bracket` | `str` | `"]"` | 右括弧の形。`r"\rangle"`とペアになります。 |
| `stretch_brackets` | `bool` | `True` | 括弧が行列の高さに合わせて伸びるかどうか。`False`の場合、縦長の行列の括弧は伸びなくなります。 |
| `bracket_config` | `dict` | `{}` | 括弧のスタイル設定。サンプルでは`{"color": ORANGE}`を使用します。 |

メソッド: `get_rows()` / `get_columns()` / `get_entries()` / `get_brackets()` / `get_mob_matrix()` は対応する構造体を返します。`set_row_colors(*colors)` / `set_column_colors(*colors)` は行/列ごとに色付けします。`add_background_to_entries()` は後から各セルに背景を追加します。

#### サンプル: 12個のコンストラクタ引数と3つのメソッドを順に実行

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成する
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("13-Matrix", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        stage = VGroup()   # 前のステップの行列+キャプション: 次のステップの前にフェードアウトして重ならないようにする
        def show(mob, cap, t=0.55):
            nonlocal stage
            grp = VGroup(mob, Text(cap, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.35))
            if len(stage):
                win.play(FadeOut(stage), run_time=0.2)
            win.play(Write(mob), run_time=t)
            win.play(FadeIn(grp[1]), run_time=0.25)
            stage = grp

        # —— デフォルト引数: 2x2整数行列 ——
        show(Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}), "Matrix([[1,2],[3,4]])")

        # —— v_buff / h_buff: 行と列の間隔 ——
        show(Matrix([[1, 2], [3, 4]], v_buff=1.6, h_buff=2.6, element_to_mobject_config={"font_size": 40}),
             "v_buff=1.6  h_buff=2.6")

        # —— bracket_h_buff / bracket_v_buff: 括弧と内容の間の間隔 ——
        show(Matrix([[1, 2], [3, 4]], bracket_h_buff=0.8, bracket_v_buff=0.7, element_to_mobject_config={"font_size": 40}),
             "bracket_h_buff=0.8  bracket_v_buff=0.7")

        # —— left_bracket / right_bracket: 括弧の形を交換する ——
        show(Matrix([[1, 2], [3, 4]], left_bracket="(", right_bracket=")", element_to_mobject_config={"font_size": 40}),
             'left_bracket="("  right_bracket=")"')
        show(Matrix([[1, 2], [3, 4]], left_bracket=r"\langle", right_bracket=r"\rangle", element_to_mobject_config={"font_size": 40}),
             'left_bracket=r"\\langle"  right_bracket=r"\\rangle"')

        # —— stretch_brackets=False: 括弧が高さに合わせて伸びなくなる（縦長の行列で明らか） ——
        show(Matrix([[1], [2], [3], [4]], stretch_brackets=False, element_to_mobject_config={"font_size": 34}),
             "stretch_brackets=False")

        # —— add_background_rectangles_to_entries / include_background_rectangle ——
        show(Matrix([[1, 2], [3, 4]], add_background_rectangles_to_entries=True, element_to_mobject_config={"font_size": 40}),
             "add_background_rectangles_to_entries=True")
        show(Matrix([[1, 2], [3, 4]], include_background_rectangle=True, element_to_mobject_config={"font_size": 40}),
             "include_background_rectangle=True")

        # —— element_to_mobject / element_to_mobject_config: 要素描画クラスを交換する ——
        show(Matrix([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                    element_to_mobject_config={"font_size": 36}),
             'element_to_mobject=Text  config={"font_size": 36}')

        # —— element_alignment_corner: セル内の位置合わせコーナーを交換する（要素のサイズが異なるときに可視） ——
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=UL, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=UL")
        show(Matrix([[1.2345, 2], [3, 4]], element_alignment_corner=DR, element_to_mobject_config={"font_size": 36}),
             "element_alignment_corner=DR (default)")

        # —— bracket_config: 括弧のスタイルのみを変更する ——
        show(Matrix([[1, 2], [3, 4]], bracket_config={"color": ORANGE}, element_to_mobject_config={"font_size": 40}),
             'bracket_config={"color": ORANGE}')

        # —— メソッド: set_column_colors / set_row_colors / add_background_to_entries / get_* ——
        win.play(FadeOut(stage), run_time=0.25)   # まず前のステップの比較をクリアする
        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        m2 = m.copy()
        win.play(Write(m), run_time=0.5)
        m.set_column_colors(RED, BLUE)   # "set_column_colors(*colors)"メソッド
        win.play(Write(m), run_time=0.3)
        win.play(FadeOut(m), run_time=0.25)
        m2.set_row_colors(GREEN, PURPLE)   # "set_row_colors(*colors)"メソッド
        m2.add_background_to_entries()   # "add_background_to_entries()"メソッド
        win.play(Write(m2), run_time=0.5)   # 行の色 + セルごとの背景ブロック
        info = Text("entries=%d rows=%d cols=%d brackets=%d" % (
            len(m2.get_entries()), len(m2.get_rows()), len(m2.get_columns()),
            len(m2.get_brackets())), font_size=20, color=GREY_B).next_to(m2, DOWN, buff=0.4)
        win.play(FadeIn(info), run_time=0.3)   # "get_entries / get_rows / get_columns / get_brackets"メソッド
        win.play(Wait(0.4))   # 結果を見るために保持する
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2: DecimalMatrix —— 小数行列 ========================
```

このコードの動作: 同じ2×2行列をセクションごとに作り直します。

- 最初はデフォルトの外観、その後1つずつ: `v_buff`/`h_buff`、`bracket_h_buff`/`bracket_v_buff`、`left_bracket`/`right_bracket`（丸括弧、山括弧）、`stretch_brackets`、2種類の背景ブロック、`element_to_mobject`、`element_alignment_corner`、`bracket_config`。各セクションの下に引数キャプションの行があります。
- 最後のセクションはメソッドを示します: `set_column_colors`は列ごとに色付け、`set_row_colors`は行ごとに色付け、`add_background_to_entries()`は後から背景を追加し、その後`get_entries/get_rows/get_columns/get_brackets`の長さが1行の読み取り値として表示されます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-matrix.mp4" controls width="560"></video>

> 注意: `**kwargs`はすべて`Mobject.__init__`に渡されるため、`font_size`のような「存在しそうな」キーは実際には`TypeError`を発生させます。括弧はLaTeXで描画されます — `stretch_brackets=False`は伸縮を止めるだけで、形状は依然としてLaTeXを通ります — そのため括弧のスタイルは`bracket_config`で色付けすることもできます。

### `DecimalMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 必須 | 数値データ（浮動小数点数）。 |
| `element_to_mobject` | `class`/`callable` | `DecimalNumber` | 要素描画クラス。`DecimalNumber`（デフォルト）または数値を受け付ける別のクラス（`Integer`など）を指定できます。`Text`/`MathTex`を指定しないでください — `Text(1.2)`は`AttributeError`を発生させます。 |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | 要素設定。サンプルでは小数位を1桁/3桁/0桁をそれぞれ1回ずつ実行します。 |

#### サンプル: 1桁 / 3桁 / 0桁 + `Integer`描画への切り替え

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成する
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("13-DecimalMatrix", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— デフォルト: element_to_mobject=DecimalNumber, 設定のnum_decimal_places=1 ——
        d1 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("DecimalMatrix([[...]])", font_size=18, color=GREY_B).next_to(d1, DOWN, buff=0.35)
        win.play(Write(d1), FadeIn(cap1), run_time=0.6)   # デフォルトの小数位1桁

        # —— element_to_mobject_config: 小数位を3桁に変更 ——
        d2 = DecimalMatrix([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3, "font_size": 40}).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(d2, DOWN, buff=0.35)
        win.play(Write(d2), FadeIn(cap2), run_time=0.6)   # 3桁を保持

        # —— element_to_mobject_config: 小数位0桁 = 丸め表示 ——
        d3 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]],
                           element_to_mobject_config={"num_decimal_places": 0, "font_size": 40}).move_to(DOWN * 1.8)
        cap3 = Text("num_decimal_places=0", font_size=18, color=GREY_B).next_to(d3, DOWN, buff=0.35)
        win.play(Write(d3), FadeIn(cap3), run_time=0.6)   # 0桁 = 丸め表示

        # —— element_to_mobject: クラス全体を交換（Integer描画に切り替え、要素は整数になる） ——
        # Text/MathTexに交換しない: それらは文字列を要求し、DecimalMatrixの要素は浮動小数点数なので、
        # Text(1.2)はすぐにAttributeErrorを発生させる（実測）。
        d4 = DecimalMatrix([[1.2, 3.4], [5.6, 7.8]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.8)
        win.play(FadeOut(d3), FadeOut(cap3), run_time=0.25)
        cap4 = Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(d4, DOWN, buff=0.35)
        win.play(Write(d4), FadeIn(cap4), run_time=0.6)   # Integer描画に切り替え（小数を消す）
        win.play(Wait(0.4))   # 結果を見るために保持する
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル3: IntegerMatrix —— 整数行列 =======================
```

このコードの動作: 3つの小数行列は`element_to_mobject_config`内の`num_decimal_places`のみが異なります — 1桁（デフォルト）、3桁（より多くの小数を保持）、0桁（丸め表示）。0桁のものは最後の`element_to_mobject=Integer`のものと同じ位置に配置され、2つが同一に描画されることを示します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-decimal.mp4" controls width="560"></video>

> 注意: `element_to_mobject_config`は**完全な置き換え**であり、デフォルトとマージされません。そのため桁数を変更するときは`font_size`も書くのが最も安全です（サンプルがそうしています）。

### `IntegerMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = Integer, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 必須 | 数値データ。 |
| `element_to_mobject` | `class`/`callable` | `Integer` | 要素描画クラス。サンプルでは`DecimalNumber`に切り替えて要素を小数として植字します（`Text`/`MathTex`は数値要素でエラーを発生させます）。 |
| その他 | — | — | `Matrix`と同じ（サンプルでは`v_buff` / `h_buff`を使用）。 |

#### サンプル: デフォルト / `DecimalNumber`への切り替え / 行と列の間隔

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成する
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("13-IntegerMatrix", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— デフォルト: element_to_mobject=Integer ——
        i1 = IntegerMatrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40}).move_to(LEFT * 2.6 + UP * 0.6)
        cap1 = Text("IntegerMatrix([[...]])", font_size=18, color=GREY_B).next_to(i1, DOWN, buff=0.35)
        win.play(Write(i1), FadeIn(cap1), run_time=0.6)

        # —— element_to_mobject: DecimalNumber描画に切り替え（要素が小数として植字される） ——
        # Text/MathTexに交換しない: それらは文字列を要求し、行列の要素は数値なので、Text(1)は
        # AttributeErrorを発生させる（両エンジンで実測同一）。
        i2 = IntegerMatrix([[1.5, 2.5], [3.5, 4.5]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 1, "font_size": 40}
                           ).move_to(RIGHT * 2.6 + UP * 0.6)
        cap2 = Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(i2, DOWN, buff=0.35)
        win.play(Write(i2), FadeIn(cap2), run_time=0.6)

        # —— 残りの引数はMatrixと同じ: v_buff / h_buffも機能する ——
        i3 = IntegerMatrix([[1, 2, 3], [4, 5, 6]], v_buff=1.4, h_buff=2.2,
                           element_to_mobject_config={"font_size": 40}).move_to(DOWN * 1.9)
        cap3 = Text("v_buff=1.4  h_buff=2.2", font_size=18, color=GREY_B).next_to(i3, DOWN, buff=0.35)
        win.play(Write(i3), FadeIn(cap3), run_time=0.6)
        win.play(Wait(0.4))   # 結果を見るために保持する
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル4: MobjectMatrix —— 要素が任意のMobject =====
```

このコードの動作: 左はデフォルト（整数描画）、右は`element_to_mobject`を`DecimalNumber`に、`num_decimal_places=1`に変更しているため、要素に小数点が追加されます。3番目の2×3行列では`v_buff`/`h_buff`を変更し、残りの引数が`Matrix`と完全に共有されていることを証明します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-integer.mp4" controls width="560"></video>

> 注意: `IntegerMatrix`のデフォルト描画クラスは`Integer`（整数要素に最も自然な選択）です。小数を表示するには、`IntegerMatrix`を使用せず、直接`DecimalMatrix`を使用してください。

### `MobjectMatrix`

```python
def __init__(self, matrix: Iterable[Iterable[Any]], element_to_mobject: type[VMobject] | Callable[..., VMobject] = <identity>, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `matrix` | `list[list[Mobject]]` | 必須 | 各セルは**既成のMobject**（`Circle`/`Square`/`Dot`…）です。 |
| `element_to_mobject` | `callable` | 恒等関数 (`lambda m: m`) | 要素変換関数。サンプルでは`lambda m: m.copy().scale(0.5)`を指定してすべてを半分に縮小します。 |
| その他 | — | — | `Matrix`と同じ（サンプルでは`v_buff` / `h_buff`を使用）。 |

#### サンプル: 既成オブジェクトの配置 / 変換関数で縮小

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectMatrixDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成する
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("13-MobjectMatrix", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— デフォルトのelement_to_mobjectは恒等関数: 既成オブジェクトを直接配置する ——
        circles = MobjectMatrix([[Circle(radius=0.3, color=TEAL), Square(side_length=0.6, color=GREEN)],
                                 [Triangle(color=ORANGE).scale(0.4), Dot(radius=0.16, color=RED)]],
                                v_buff=1.0, h_buff=1.6).move_to(UP * 0.8)
        cap1 = Text("MobjectMatrix([[Circle, Square], [Triangle, Dot]])",
                    font_size=18, color=GREY_B).next_to(circles, DOWN, buff=0.35)
        win.play(Create(circles), FadeIn(cap1), run_time=0.9)

        # —— element_to_mobject: 変換関数を与える（ここではすべてを半分に縮小する） ——
        shrunk = MobjectMatrix([[Circle(radius=0.6, color=BLUE), Square(side_length=1.2, color=GOLD)],
                                [Triangle(color=PURPLE).scale(0.8), Dot(radius=0.3, color=YELLOW)]],
                               element_to_mobject=lambda m: m.copy().scale(0.5),   # "element_to_mobject"引数
                               v_buff=1.0, h_buff=1.6).move_to(DOWN * 2.2)
        cap2 = Text("element_to_mobject=lambda m: m.copy().scale(0.5)",
                    font_size=18, color=GREY_B).next_to(shrunk, DOWN, buff=0.3)
        win.play(Create(shrunk), FadeIn(cap2), run_time=0.9)
        win.play(Wait(0.5))   # 2つのグループを比較するために保持する
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル5: get_det_text —— 行列式タイトル ======================
```

このコードの動作: 上のグループは4つの既成オブジェクトをそのまま行列要素として配置し、間隔だけを渡します。下のグループの要素は最初に大きく作られ、その後`element_to_mobject=lambda m: m.copy().scale(0.5)`に渡されます。画面上では2つのグループは同じサイズです — この引数が「各セルのオブジェクトに対する変換関数」であり、スケーリング、色変更、コピーなどを一様に適用できることを示しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-mobject.mp4" controls width="560"></video>

> 注意: 変換関数内では、変更する前に`m.copy()`を呼び出してください。渡されたオブジェクトを直接変更すると、呼び出し元が保持しているオブジェクトも変更されます。

### `get_det_text`

```python
def get_det_text(matrix: Matrix, determinant: int | str | None = None, background_rect: bool = False, initial_scale_factor: float = 2) -> VGroup:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `matrix` | `Matrix` | 必須 | 既に構築された行列オブジェクト（符号とサイズを読み取るために使用）。 |
| `determinant` | `int \| str \| None` | `None` | 行列式の値。`None`の場合は`det(...)`のみを書き、値が与えられた場合は`det(A) = value`を書きます。 |
| `background_rect` | `bool` | `False` | このテキストに背景矩形を付けてパディングするかどうか。 |
| `initial_scale_factor` | `float` | `2` | 初期スケール（サンプルでは1.0 / 1.4を比較）。 |

#### サンプル: detのみ / 値を付けて / 背景と拡大

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DetTextDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成する
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("13-get_det_text", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        m = Matrix([[1, 2], [3, 4]], element_to_mobject_config={"font_size": 40})
        win.play(Write(m), run_time=0.5)   # まず行列を配置

        # —— determinant=None: det(...)のみを書く ——
        d0 = get_det_text(m, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # "matrix / initial_scale_factor"引数
        win.play(FadeIn(d0), run_time=0.4)

        # —— determinantに値を指定: det(A) = valueを書く ——
        d1 = get_det_text(m, determinant=-2, initial_scale_factor=1.0).next_to(m, DOWN, buff=0.5)   # "determinant"引数
        win.play(FadeOut(d0), FadeIn(d1), run_time=0.4)

        # —— background_rect=True: このテキストに黒い背景を付けてパディングする ——
        d2 = get_det_text(m, determinant=-2, background_rect=True,
                          initial_scale_factor=1.4).next_to(m, DOWN, buff=0.5)   # "background_rect / initial_scale_factor"引数
        win.play(FadeOut(d1), FadeIn(d2), run_time=0.5)   # 背景付きの大きいテキスト
        win.play(Wait(0.5))   # 結果を見るために保持する
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル6: matrix_to_tex_string —— LaTeX文字列への変換 =====
```

このコードの動作: 2×2行列を配置した後、`get_det_text`が3回呼び出されます — 最初は`determinant`を渡さず（`det(...)`のみ）、2回目は`-2`を与え（`det(A) = -2`を書く）、3回目は`background_rect=True`とより大きな`initial_scale_factor`を与えるため、テキストに背景とより大きなフォントサイズが付きます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-dettext.mp4" controls width="560"></video>

> 注意: `VGroup`（テキスト + オプションの背景ブロック）を返すため、`next_to(matrix, DOWN)`で直接配置でき、`FadeIn`/`Transform`を全体として受け取ることもできます。

### `matrix_to_tex_string`

```python
def matrix_to_tex_string(matrix: np.ndarray) -> str:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 必須 | 2Dデータ。括弧なしの裸の配列LaTeX文字列を返します。 |

#### サンプル: 2つの配列サイズを文字列に変換して画面に表示

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexStringDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成する
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("13-matrix_to_tex_string", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— 引数は1つだけ: 2Dデータ; str（裸の配列、括弧なし）を返す ——
        for i, data in enumerate([np.array([[1, 2], [3, 4]]),
                                  np.array([[1, 2, 3], [4, 5, 6]])]):
            s = matrix_to_tex_string(data)   # "matrix"引数
            lbl = Text(s.replace(" ", ""), font_size=20, color=TEAL).move_to([0, 0.9 - i * 1.8, 0])
            cap = Text("matrix_to_tex_string(%d x %d)" % data.shape,
                       font_size=18, color=GREY_B).next_to(lbl, DOWN, buff=0.25)
            win.play(FadeIn(lbl), FadeIn(cap), run_time=0.5)   # 文字列を直接画面に表示
        win.play(Wait(0.5))   # 結果を見るために保持する
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル7: matrix_to_mobject —— MathTexオブジェクトへの変換 ======
```

このコードの動作: 2×2と2×3の配列がそれぞれLaTeX文字列に変換され、文字列自体が画面に直接表示されます（キャプションが配列サイズをラベル付けします）— これは`MathTex(..., tex_to_color_map=...)`を超えて「LaTeXを自分で組み立てたい」ときに使う低レベル関数です。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texstr.mp4" controls width="560"></video>

> 注意: 返される文字列には**括弧がありません**（行列オブジェクトではありません）。括弧が必要なら、自分で`\left[` / `\right]`を書くか、単に`Matrix`を使用してください。

### `matrix_to_mobject`

```python
def matrix_to_mobject(matrix: np.ndarray) -> MathTex:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `matrix` | `list \| np.ndarray` | 必須 | 2Dデータ。画面に直接表示できる`MathTex`を返します（これも括弧なし）。 |

#### サンプル: 整数配列と小数配列をオブジェクトに変換

```python
import os
import subprocess
import sys
import numpy as np
from real_time_manim import (
    Scene, Matrix, DecimalMatrix, IntegerMatrix, MobjectMatrix, Integer,
    get_det_text, matrix_to_tex_string, matrix_to_mobject, DecimalNumber,
    Text, Circle, Square, Triangle, Dot, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN, DR, UL, MED_SMALL_BUFF,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TexMobjectDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成する
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインドする
        title = Text("13-matrix_to_mobject", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.5)   # タイトルを書く

        # —— ここでも引数は2Dデータのみ; MathTexを返し、画面に直接表示/アニメーション可能 ——
        mob = matrix_to_mobject(np.array([[1, 2], [3, 4]]))   # "matrix"引数
        cap = Text("matrix_to_mobject(np.array([[1,2],[3,4]]))",
                   font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.4)
        win.play(Write(mob), FadeIn(cap), run_time=0.7)   # 裸の配列の植字（括弧なし）

        mob2 = matrix_to_mobject(np.array([[1.5, 2.5], [3.5, 4.5]])).next_to(mob, DOWN, buff=1.2)
        cap2 = Text("matrix_to_mobject(2 x 2 floats)", font_size=18, color=GREY_B).next_to(mob2, DOWN, buff=0.4)
        win.play(Write(mob2), FadeIn(cap2), run_time=0.7)   # 小数も植字される
        win.play(Wait(0.5))   # 結果を見るために保持する
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 2つの配列がそれぞれ`MathTex`オブジェクトになり、`Write`で表示されます — 整数のものはそのまま表示され、小数のものはLaTeXで植字されます。通常の`MathTex`なので、`set_color_by_tex`や`Transform`などを続けて使用できます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/13-Matrices-texmob.mp4" controls width="560"></video>

> 注意: `matrix_to_tex_string`との唯一の違いは、文字列を返すか既成のオブジェクトを返すかです。どちらも括弧は付かないため、括弧が必要なら`Matrix`を使用してください。

---

関連: [LaTeX](09-LaTeX.md) · [数値と変数](12-Numbers-and-Variables.md) · [表](14-Tables.md)