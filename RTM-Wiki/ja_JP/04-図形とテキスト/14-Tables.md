# Tables

2次元リストから罫線付きテーブルを生成します。定義は `mobject/table.py` にあります。クラスごとに1つのサンプルがあり、`Table` のサンプルは**コンストラクタの全引数**を巡回します。`MathTable` / `MobjectTable` / `IntegerTable` / `DecimalTable` は以前は「個別に撮影されなかった」ものですが、現在は追加されています。

> **セルのレンダリングクラスが「何を入れることができるか」を決定します**:
>
> - `Table` のデフォルトは `Paragraph`（プレーンテキスト）
> - `MathTable` のデフォルトは `MathTex`（LaTeXを経由）
> - `MobjectTable` のデフォルトは恒等関数（既製のオブジェクトを直接配置）
> - `IntegerTable`/`DecimalTable` のデフォルトは `Integer`/`DecimalNumber`（**数値**）
>
> 要素の型がレンダリングクラスと一致しない場合、エラーが発生します（`Text`/`MathTex` に数値要素を渡すと `AttributeError` が発生します。これは [行列](13-行列.md) と同じ罠です）。
>
> **`Table` は `VGroup` を継承します**: したがって、一般的な `VGroup` のテクニック（`arrange`、`scale`、全体の色付け、添字によるインデックス）がすべて機能します。テーブル固有の3つのメソッド `get_cell` / `add_highlighted_cell` / `create` については [Table メソッド](14b-Table-メソッド.md) を参照してください。

## 引数

### `Table`

```python
def __init__(self, table: Iterable[Iterable[Any]], row_labels: Iterable[VMobject] | None = None, col_labels: Iterable[VMobject] | None = None, top_left_entry: VMobject | None = None, v_buff: float = 0.8, h_buff: float = 1.3, include_outer_lines: bool = False, include_inner_lines: bool = True, add_background_rectangles_to_entries: bool = False, entries_background_color: ManimColor = BLACK, include_background_rectangle: bool = False, background_rectangle_color: ManimColor = BLACK, element_to_mobject: type[VMobject] | Callable[..., VMobject] = Paragraph, element_to_mobject_config: dict = {}, arrange_in_grid_config: dict = {}, line_config: dict = {}, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `table` | `list[list]` | required | 2次元の内容（要素は `element_to_mobject` で受け入れられる必要があります） |
| `row_labels` | `list[Mobject] \| None` | `None` | 行ラベル（サンプルでは2つの `Text` を指定） |
| `col_labels` | `list[Mobject] \| None` | `None` | 列ラベル |
| `top_left_entry` | `Mobject \| None` | `None` | 左上のセル。**行ラベルと列ラベルの両方が与えられた場合のみ使用可能** |
| `v_buff` | `float` | `0.8` | 行間隔。サンプルでは `1.6` を使用 |
| `h_buff` | `float` | `1.3` | 列間隔。サンプルでは `2.6` を使用 |
| `include_outer_lines` | `bool` | `False` | 最外側の枠線を描画するかどうか。サンプルでは `include_inner_lines` との組み合わせで比較 |
| `include_inner_lines` | `bool` | `True` | 内側のグリッド線を描画するかどうか |
| `add_background_rectangles_to_entries` | `bool` | `False` | **各セル**に背景を追加 |
| `entries_background_color` | `ManimColor` | `BLACK` | セルごとの背景色。サンプルでは `TEAL` を使用 |
| `include_background_rectangle` | `bool` | `False` | **テーブル全体**に1つの背景を追加 |
| `background_rectangle_color` | `ManimColor` | `BLACK` | テーブル全体の背景色。サンプルでは `GREEN` を使用 |
| `element_to_mobject` | `class`/`callable` | `Paragraph` | セルのレンダリングクラス。サンプルでは `Text` に切り替え |
| `element_to_mobject_config` | `dict` | `{}` | レンダリングクラスに渡される設定（例: `{"font_size": 34}`） |
| `arrange_in_grid_config` | `dict` | `{}` | グリッド配置の設定。サンプルでは `{"cell_alignment": UP}` を使用 |
| `line_config` | `dict` | `{}` | 線のスタイル。サンプルでは `{"stroke_width": 4, "color": YELLOW}` を使用 |

メソッド: `get_rows()` / `get_columns()` / `get_entries()`（部分構造を返す）、`get_horizontal_lines()` / `get_vertical_lines()`（線オブジェクトを返す）、`set_row_colors(*colors)` / `set_column_colors(*colors)`（行/列ごとに色付け）、`add_background_to_entries(color)`（後から全セルに背景を追加）。

#### サンプル: 15個のコンストラクタ引数 + 6つのメソッドを巡回

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("14-Table", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        stage = VGroup()   # 現在のセクションのテーブル+キャプション：前のセクションを先にフェードアウトして重ならないようにする
        def show(mob, capt, t=0.6):
            nonlocal stage
            c = Text(capt, font_size=18, color=GREY_B).next_to(mob, DOWN, buff=0.3)
            if len(stage):
                win.play(FadeOut(stage), run_time=0.7)
            win.play(Write(mob), FadeIn(c), run_time=t)
            stage = VGroup(mob, c)

        # —— デフォルト：内側のグリッド線のみ描画され、セルはParagraphでレンダリング ——
        t1 = Table([["a", "b"], ["c", "d"]], element_to_mobject=Text,
                   element_to_mobject_config={"font_size": 34})   # "table"引数
        t1.scale(0.8).move_to([0, 0.6, 0])
        show(t1, "Table([[a,b],[c,d]])")

        # —— include_outer_lines / include_inner_lines：外枠と内側の線 ——
        t2 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True, include_inner_lines=False,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t2.scale(0.8).move_to([0, 0.6, 0])   # "include_outer_lines / include_inner_lines"引数
        show(t2, "outer=True inner=False")

        # —— line_config：線のスタイル ——
        t3 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   line_config={"stroke_width": 4, "color": YELLOW},   # "line_config"引数
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t3.scale(0.8).move_to([0, 0.6, 0])
        show(t3, "line_config=thick yellow")

        # —— row_labels / col_labels / top_left_entry ——
        t4 = Table([["1", "2"], ["3", "4"]],
                   row_labels=[Text("R1", font_size=28), Text("R2", font_size=28)],   # "row_labels"引数
                   col_labels=[Text("C1", font_size=28), Text("C2", font_size=28)],   # "col_labels"引数
                   top_left_entry=Text("T", font_size=28, color=TEAL),   # "top_left_entry"引数
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t4.scale(0.85).move_to([0, 0.4, 0])
        show(t4, "row/col_labels + top_left_entry", t=0.7)

        # —— v_buff / h_buff + arrange_in_grid_config ——
        t5 = Table([["a", "b"], ["c", "d"]], v_buff=1.6, h_buff=2.6,   # "v_buff / h_buff"引数
                   arrange_in_grid_config={"cell_alignment": UP},   # "arrange_in_grid_config"引数
                   include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t5.scale(0.7).move_to([0, 0.4, 0])
        show(t5, "v_buff/h_buff/cell_alignment", t=0.7)

        # —— 2種類の背景：セルごとの背景 + テーブル全体の背景 ——
        t6 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   add_background_rectangles_to_entries=True,   # "add_background_rectangles_to_entries / entries_background_color"引数
                   entries_background_color=TEAL,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.7).move_to([0, 0.4, 0])
        show(t6, "per-cell bg TEAL")

        # —— include_background_rectangle + background_rectangle_color ——
        t7 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   include_background_rectangle=True,   # "include_background_rectangle / background_rectangle_color"引数
                   background_rectangle_color=GREEN,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32}).scale(0.8).move_to([-2.6, 0.2, 0])
        win.play(FadeOut(stage), run_time=0.7)
        win.play(Write(t7), FadeIn(Text("whole-table bg GREEN", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.3)), run_time=0.6)

        # —— メソッド：行・列・セルの読み取り、行と列の色付け、枠と内側の線分、後から背景を追加 ——
        info = VGroup(
            Text("rows=%d cols=%d entries=%d" % (len(t7.get_rows()), len(t7.get_columns()), len(t7.get_entries())), font_size=18, color=GREY_B),   # "get_rows / get_columns / get_entries"メソッド
            Text("h_lines=%d v_lines=%d" % (len(t7.get_horizontal_lines()), len(t7.get_vertical_lines())), font_size=18, color=GREY_B),   # "get_horizontal_lines / get_vertical_lines"メソッド
        ).arrange(DOWN, buff=0.12).move_to([2.6, 0.6, 0])
        win.play(FadeIn(info), run_time=1.0)
        c7 = Text("set_column_colors(RED, BLUE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85)
        win.play(FadeIn(c7), run_time=0.8)
        t7.set_column_colors(RED, BLUE)   # "set_column_colors(*colors)"メソッド
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("set_row_colors(ORANGE, PURPLE)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.set_row_colors(ORANGE, PURPLE)   # "set_row_colors(*colors)"メソッド
        win.play(Write(t7), run_time=0.9)
        c7.become(Text("add_background_to_entries(TEAL)", font_size=18, color=GREY_B).next_to(t7, DOWN, buff=0.85))
        t7.add_background_to_entries(TEAL)   # "add_background_to_entries(color)"メソッド
        win.play(Write(t7), run_time=1.0)
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2: MathTable —— 数式テーブル =============================
```

このコードの動作: 一度に1つの引数または引数のグループを交換し、各セクションにはキャプション行が付きます。

- デフォルト：内側のグリッド線のみ、セルは `Paragraph` を経由。
- `include_outer_lines=True` + `include_inner_lines=False`：外枠のみ。
- `line_config` を太い黄色の線に変更。
- `row_labels`/`col_labels`/`top_left_entry` を同時に指定。
- `v_buff`/`h_buff` を引き離し、さらに `arrange_in_grid_config={"cell_alignment": UP}`。
- 「セルごとの背景 `TEAL`」を実演。
- 「テーブル全体の背景 `GREEN`」を実演。
- 最後のセクションではメソッドを実行：`get_rows/get_columns/get_entries` と `get_horizontal_lines/get_vertical_lines` のカウントを読み取りとして表示し、その後 `set_column_colors`、`set_row_colors`、`add_background_to_entries(TEAL)` を順に実行。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-table.mp4" controls width="560"></video>

> 注意: `top_left_entry` は**行ラベルと列ラベルの両方**が与えられた場合にのみ表示されます（テーブルは左上隅にそのためのスペースを空ける必要があります）。`set_row_colors`/`set_column_colors` は「行/列ごとにブラシで色を塗る」もので、後からの呼び出しが同じセルに対する以前の呼び出しの色を上書きします。

### `MathTable`

```python
def __init__(self, table: Iterable[Iterable[str]], element_to_mobject: type[SingleStringMathTex] = MathTex, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `table` | `list[list[str]]` | required | セルのテキスト（LaTeX数学モードを経由するため、`r"\frac{a}{b}"` を直接書けます） |
| `element_to_mobject` | `class` | `MathTex` | セルのレンダリングクラス。サンプルでは `Text` に切り替え（通常のテキスト組版に変更） |
| その他 | — | — | `Table` とまったく同じ（サンプルではラベル、`line_config`、`v_buff`/`h_buff`、セルごとの背景を使用） |

#### サンプル: 数式セル / `Text` に切り替え / ラベル + 線スタイル + 間隔 + 背景

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MathTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("14-MathTable", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— デフォルト：セルはMathTex（LaTeX数学モード）でレンダリング ——
        mt = MathTable([[r"x^2", r"\sqrt{y}"], [r"\frac{a}{b}", r"\sum_{i=1}^{n} i"]],
                       include_outer_lines=True, fill_opacity=0)   # the "table" parameter
        mt.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Write(mt), FadeIn(Text("MathTable (LaTeX cells)", font_size=18, color=GREY_B).next_to(mt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject：Textに切り替え（テキストとして読めるセルに対してのみ意味がある） ——
        mt2 = MathTable([["x", "y"], ["a", "b"]],
                        element_to_mobject=Text,   # "element_to_mobject"引数
                        include_outer_lines=True, fill_opacity=0)
        mt2.scale(0.9).move_to([3.0, 1.0, 0])
        win.play(Write(mt2), FadeIn(Text("element_to_mobject=Text", font_size=18, color=GREY_B).next_to(mt2, DOWN, buff=0.35)), run_time=1.3)

        # —— 残りの引数はTableと同じ：ラベル、線、間隔、背景 ——
        self.clear()   # ステージをクリア：前のセクションのテーブルとキャプションを一緒に取り除く
        self.add(title)
        mt3 = MathTable([[r"1", r"2"], [r"3", r"4"]],
                        row_labels=[MathTex(r"i"), MathTex(r"j")],
                        col_labels=[MathTex(r"a"), MathTex(r"b")],
                        top_left_entry=MathTex(r"\times"),
                        include_outer_lines=True, include_inner_lines=True,
                        line_config={"stroke_width": 3, "color": ORANGE},
                        v_buff=1.0, h_buff=1.6,
                        add_background_rectangles_to_entries=True,
                        entries_background_color=BLUE)
        mt3.scale(0.8).move_to([0, -2.0, 0])
        win.play(Write(mt3), FadeIn(Text("labels + line style + spacing + per-cell bg", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル3: MobjectTable —— セル内の図形 =====================
```

このコードの動作: 3つのブロックです。

- 左側では、4つの数式が `MathTex` でレンダリングされます（`x^2`、`\sqrt{y}`、`\frac{a}{b}`、`\sum`）。LaTeX数学モードの組版を示しています。
- 右側では、`element_to_mobject` が `Text` に切り替えられ、同じセル内容が通常のテキストとして組版されます。
- 下部は完全な設定です：行と列のラベル + `top_left_entry` すべて `MathTex`、太いオレンジの `line_config`、`v_buff`/`h_buff` を引き離し、`BLUE` のセルごとの背景。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mathtable.mp4" controls width="560"></video>

> 注意: `MathTable` のセル文字列は**有効なLaTeXである必要があります**（エスケープされていないアンダースコア、`%` などはコンパイルに失敗します）。通常のテキストを入れるには `Text` または `element_to_mobject=Text` を使用します。

### `MobjectTable`

```python
def __init__(self, table: Iterable[Iterable[Mobject]], element_to_mobject: Callable = <identity>, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `table` | `list[list[Mobject]]` | required | 各セルは既製のMobject（`Circle`、`Square`、`Text` など） |
| `element_to_mobject` | `callable` | 恒等関数 | 要素変換関数。サンプルでは `lambda m: m.copy().scale(0.5)` を指定して均一に縮小 |
| その他 | — | — | `Table` と同じ（サンプルでは `v_buff`/`h_buff`/`line_config` を使用） |

#### サンプル: 既製オブジェクトの配置 / 変換関数で縮小 / 図形とテキストの混在

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MobjectTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("14-MobjectTable", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— デフォルトのelement_to_mobjectは恒等関数：既製のオブジェクトを直接配置 ——
        m1 = MobjectTable([[Circle(radius=0.3, color=BLUE), Square(side_length=0.6, color=GREEN)],
                           [Dot(radius=0.16, color=RED), Star(color=ORANGE).scale(0.35)]],
                          include_outer_lines=True)   # "table"引数
        m1.scale(0.9).move_to([-3.4, 1.0, 0])
        win.play(Create(m1), FadeIn(Text("MobjectTable([[Circle, Square], …])", font_size=18, color=GREY_B).next_to(m1, DOWN, buff=0.35)), run_time=1.6)

        # —— element_to_mobject：均一な変換（ここでは各オブジェクトを半分に縮小） ——
        m2 = MobjectTable([[Circle(radius=0.6, color=TEAL), Square(side_length=1.2, color=GOLD)],
                           [Dot(radius=0.3, color=PURPLE), Star(color=YELLOW).scale(0.7)]],
                          element_to_mobject=lambda m: m.copy().scale(0.5),   # "element_to_mobject"引数
                          include_outer_lines=True, v_buff=1.2, h_buff=1.6)
        m2.scale(0.9).move_to([2.8, 1.0, 0])
        win.play(Create(m2), FadeIn(Text("element_to_mobject=lambda m: m.copy().scale(0.5)", font_size=18, color=GREY_B).next_to(m2, DOWN, buff=0.35)), run_time=1.6)

        # —— 図形 + テキスト混在：1つのセルはオブジェクト、1つのセルはテキスト ——
        self.clear()   # ステージをクリア：前のセクションのテーブルとキャプションを一緒に取り除く
        self.add(title)
        m3 = MobjectTable([[Text("circle", font_size=30, color=BLUE), Circle(radius=0.28, color=BLUE)],
                           [Text("square", font_size=30, color=GREEN), Square(side_length=0.55, color=GREEN)]],
                          include_outer_lines=True, v_buff=1.0, h_buff=1.4,
                          line_config={"stroke_width": 3, "color": GREY_B})
        m3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Create(m3), FadeIn(Text("shapes and text mixed", font_size=18, color=GREY_B).next_to(m3, DOWN, buff=0.35)), run_time=0.9)
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル4: IntegerTable —— 整数テーブル ========================
```

このコードの動作: 3つのブロックです。

- 左側では、4つの図形（円、正方形、点、星）が直接配置されます。
- 右側では、要素を最初に大きくしてから `element_to_mobject=lambda m: m.copy().scale(0.5)` に渡します。画面上では2つのグループは同じサイズで、この引数が「各セルのオブジェクトに対する変換関数」であることを示しています。
- 下部では、同じテーブル内でテキストと図形が混在し、1つのセルはテキスト、1つのセルは図形です。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-mobjecttable.mp4" controls width="560"></video>

> 注意: 変換関数内では、変更する前に `m.copy()` を呼び出してください。渡されたオブジェクトを直接変更すると、呼び出し元が保持しているオブジェクトも変更されます。テーブルの線は**別個のオブジェクト**であり、セルと一緒にスケールされません。

### `IntegerTable`

```python
def __init__(self, table: Iterable[Iterable[int]], element_to_mobject: type[Integer] = Integer, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `table` | `list[list[int]]` | required | 整数データ |
| `element_to_mobject` | `class` | `Integer` | セルのレンダリングクラス。サンプルでは `DecimalNumber` に切り替え（数値要素は `num_decimal_places=0` で受け入れられます） |
| その他 | — | — | `Table` と同じ（サンプルでは行と列のラベル + `color` を使用） |

#### サンプル: デフォルト / `DecimalNumber` に切り替え / ラベル付きで色付け

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class IntegerTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("14-IntegerTable", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— デフォルト：セルはIntegerでレンダリング ——
        it = IntegerTable([[1, 2, 3], [4, 5, 6]], include_outer_lines=True)   # "table"引数
        it.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(it), FadeIn(Text("IntegerTable([[1,2,3],[4,5,6]])", font_size=18, color=GREY_B).next_to(it, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject：DecimalNumberに切り替え（任意の数値要素が受け入れられます） ——
        it2 = IntegerTable([[7, 8], [9, 10]], element_to_mobject=DecimalNumber,
                           element_to_mobject_config={"num_decimal_places": 0},   # "element_to_mobject / config"引数
                           include_outer_lines=True)
        it2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(it2), FadeIn(Text("element_to_mobject=DecimalNumber", font_size=18, color=GREY_B).next_to(it2, DOWN, buff=0.35)), run_time=1.5)

        # —— 残りの引数はTableと同じ：行と列のラベル + 色 ——
        self.clear()   # ステージをクリア：前のセクションのテーブルとキャプションを一緒に取り除く
        self.add(title)
        it3 = IntegerTable([[10, 20], [30, 40]],
                           row_labels=[Text("r1", font_size=26), Text("r2", font_size=26)],
                           col_labels=[Text("c1", font_size=26), Text("c2", font_size=26)],
                           include_outer_lines=True, v_buff=1.2, h_buff=2.0,
                           color=TEAL)
        it3.scale(0.85).move_to([0, -2.0, 0])
        win.play(Write(it3), FadeIn(Text("labels + color=TEAL", font_size=18, color=GREY_B).move_to([0, -3.6, 0])), run_time=0.8)
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル5: DecimalTable —— 小数テーブル =========================
```

このコードの動作: 3つのブロックです。

- 左側では、デフォルトの `Integer` でレンダリングされた2×3の整数テーブル。
- 右側では `DecimalNumber` に切り替え、`element_to_mobject_config={"num_decimal_places": 0}` を指定。整数版と視覚的に同一で、2つが同等であることを証明します。
- 下部では行と列のラベルを追加し、`v_buff`/`h_buff` を引き離し、テーブル全体に `color=TEAL` を指定します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-integertable.mp4" controls width="560"></video>

> 注意: 数値要素を `Text`/`MathTex` に切り替えないでください（これらは文字列を要求します）。代わりに別の数値クラスに切り替えます。`color` はセルとグリッド線の両方に同時に作用します。

### `DecimalTable`

```python
def __init__(self, table: Iterable[Iterable[float]], element_to_mobject: type[DecimalNumber] = DecimalNumber, element_to_mobject_config: dict = {"num_decimal_places": 1}, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `table` | `list[list[float]]` | required | 小数データ |
| `element_to_mobject` | `class` | `DecimalNumber` | セルのレンダリングクラス。サンプルでは `Integer` に切り替え（丸め表示） |
| `element_to_mobject_config` | `dict` | `{"num_decimal_places": 1}` | セルの設定。サンプルでは小数第3位と `{"font_size": 40}` を使用 |
| その他 | — | — | `Table` と同じ |

#### サンプル: デフォルトの小数第1位 / 小数第3位 / `Integer` に切り替え

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Table, MathTable, MobjectTable, IntegerTable, DecimalTable, Integer,
    DecimalNumber, Text, MathTex, Square, Circle, Dot, Arrow, Star, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class DecimalTableDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("14-DecimalTable", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— デフォルトの num_decimal_places=1 ——
        dt = DecimalTable([[1.25, 3.5], [7.75, 9.0]], include_outer_lines=True)   # "table"引数
        dt.scale(0.9).move_to([-3.2, 1.0, 0])
        win.play(Write(dt), FadeIn(Text("default 1 decimal", font_size=18, color=GREY_B).next_to(dt, DOWN, buff=0.35)), run_time=0.8)

        # —— element_to_mobject_config：小数第3位 ——
        dt2 = DecimalTable([[1.2345, 3.4567], [5.6789, 7.891]],
                           element_to_mobject_config={"num_decimal_places": 3},   # "element_to_mobject_config"引数
                           include_outer_lines=True)
        dt2.scale(0.9).move_to([2.4, 1.0, 0])
        win.play(Write(dt2), FadeIn(Text("num_decimal_places=3", font_size=18, color=GREY_B).next_to(dt2, DOWN, buff=0.35)), run_time=1.5)

        # —— element_to_mobject：Integerに切り替え（任意の数値要素が受け入れられ、ここでは丸められます） ——
        self.clear()   # ステージをクリア：前のセクションのテーブルとキャプションを一緒に取り除く
        self.add(title)
        dt3 = DecimalTable([[1.25, 3.5], [7.75, 9.0]], element_to_mobject=Integer,
                           element_to_mobject_config={"font_size": 40},   # "element_to_mobject"引数
                           include_outer_lines=True)
        dt3.scale(0.9).move_to([0, -2.0, 0])
        win.play(Write(dt3), FadeIn(Text("element_to_mobject=Integer", font_size=18, color=GREY_B).next_to(dt3, DOWN, buff=0.35)), run_time=1.5)
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 3つのブロックです。

- 左側では、デフォルトの小数第1位。
- 右側では `element_to_mobject_config` を `{"num_decimal_places": 3}` に変更し、データがより多くの桁を保持します。
- 下部では `element_to_mobject` を `Integer` に切り替え、`{"font_size": 40}` を指定。セルは丸められます — このテーブルクラスが「デフォルトで数値をどうレンダリングするか」のみを決定することを示しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14-Tables-decimaltable.mp4" controls width="560"></video>

> 注意: `element_to_mobject_config` は**完全な置き換え**です（デフォルトとマージされません）。したがって、小数の桁数を変更するときは `font_size` も一緒に書くのが最も安全です（サンプルが行っている通りです）。

---

関連: [テーブルメソッド](14b-Table-メソッド.md) · [行列](13-行列.md) · [テキスト](08-テキスト.md)
