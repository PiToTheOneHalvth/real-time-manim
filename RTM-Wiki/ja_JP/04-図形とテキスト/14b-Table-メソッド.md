# Table メソッド

[Tables](14-Tables.md) の4つのインスタンスメソッド:セルへのハイライトブロックの追加、セルの取り出し、「既にハイライト済み」の背景ブロックの取得、そしてテーブル自身の整列された出現アニメーション。各メソッドにつき1つのサンプル。

> **位置 `pos` は `(row, column)` で、1始まりです**: `(1, 1)` は左上のセルです — Python のインデックス (0始まり) とは異なり、4つのメソッドすべてがこの同じ座標系を使用します。

## 引数

### `Table.add_highlighted_cell`

```python
def add_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | セルの位置 `(row, column)`、1始まり。サンプルでは `(1, 2)` と `(2, 1)` に1つずつ追加します |
| `color` | `ManimColor` | `YELLOW` | ハイライトブロックの色。サンプルでは `YELLOW` / `BLUE` を使用します |
| `**kwargs` | `Any` | — | 背景ブロック (`BackgroundRectangle`) に渡されます。サンプルでは `fill_opacity=0.4` を使用します |

テーブルに**背景ハイライト**をその場で追加し、テーブル自身を返します (チェーン可能)。ハイライトブロックはその後テーブルと一緒に変形します。

#### サンプル: 2つのセル、2つの色、`fill_opacity` の追加

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class HighlightDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("14b-add_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        t = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[a,b],[c,d]])", t)), run_time=1.3)

        # —— pos は (行, 列) (1始まり) で位置を指定し、color はハイライトブロックの色 ——
        t.add_highlighted_cell((1, 2), color=YELLOW)   # "pos / color" パラメータ
        win.play(Write(t), run_time=1.0)
        c1 = Text("add_highlighted_cell((1, 2), YELLOW)",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— **kwargs は背景ブロックへ渡される (例: fill_opacity) ——
        t.add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)   # "**kwargs" パラメータ
        win.play(Write(t), run_time=1.0)
        newc = Text("add_highlighted_cell((2, 1), BLUE, fill_opacity=0.4)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # 結果を見るために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 2: get_cell / get_highlighted_cell —— セルを取り出す =====
```

このコードの動作: まず2×2のテーブルを配置し、`add_highlighted_cell((1, 2), color=YELLOW)` が右上のセルをハイライトします。次に `add_highlighted_cell((2, 1), color=BLUE, fill_opacity=0.4)` が左下のセルをハイライトし、半透明にします — `**kwargs` は直接背景ブロックに渡されます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-highlight.mp4" controls width="560"></video>

> 注意: ハイライトブロックは**テーブルのサブオブジェクト**なので、後からテーブルに対して `scale`/`shift`/`set_row_colors` を行うと一緒に移動します。同じセルに繰り返し呼び出すと新しい背景ブロックが積み重なります (古いものは置き換えられません)。

### `Table.get_cell`

```python
def get_cell(self, pos: Sequence[int] = (1, 1), **kwargs) -> Polygon:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | セルの位置 `(row, column)`、1始まり。サンプルでは `(1, 2)` を使用します |
| `**kwargs` | `Any` | — | 返される `Polygon` に渡されます (例: `color=`, `fill_opacity=`) |

セルの**ポリゴン** (`Polygon`) を返します。これは単独で色を付けたりアニメーションさせたりでき、「このセルの境界線/塗りだけをハイライトする」のに適しています。

#### サンプル: セルを取り出して単独で色を付ける

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: セルのポリゴンを取得して単独でスタイルを変更 ——
        cell = t.get_cell((1, 2))   # "pos" パラメータ
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: 「既にハイライト済み」の背景ブロックを直接取得 ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # "pos / color" パラメータ
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # 結果を見るために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 3: create —— テーブルの整列された出現アニメーション ========
```

このコードの動作: 2×2のテーブルを構築し、`cell = t.get_cell((1, 2))` が右上のセルのポリゴンを取り出し、`cell.animate.set_fill(RED, 0.45)` がそのセルだけを赤く塗ります。その後 `get_highlighted_cell((2, 2), TEAL)` が右下のセルの背景ブロックを直接取得し、フェードインさせます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> 注意: `get_cell` は**セルのポリゴン** (可視のストローク付き) を返しますが、`get_highlighted_cell` の**背景矩形**とは異なります。「背景色付きのセル」を作るには後者の方が簡単です (`BackgroundRectangle` の `buff`/`fill_opacity` を自動処理してくれます)。

### `Table.get_highlighted_cell`

```python
def get_highlighted_cell(self, pos: Sequence[int] = (1, 1), color: ParsableManimColor = YELLOW, **kwargs) -> BackgroundRectangle:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `pos` | `Sequence[int]` | `(1, 1)` | セルの位置 `(row, column)`、1始まり。サンプルでは `(2, 2)` を使用します |
| `color` | `ManimColor` | `YELLOW` | 背景ブロックの色。サンプルでは `TEAL` を使用します |
| `**kwargs` | `Any` | — | `BackgroundRectangle` に渡されます (例: `fill_opacity=`, `buff=`) |

**背景矩形**オブジェクトを返します (テーブルには自動追加されません。`FadeIn`/`add` は自分で行います)。先に取得して表示するタイミングを決めたい場合に便利です。

#### サンプル: 背景ブロックを取り出してフェードインさせる

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class GetCellDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("14b-get_cell / get_highlighted_cell", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        t = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                  element_to_mobject=Text, element_to_mobject_config={"font_size": 34})
        t.scale(0.9).move_to([0, 0.6, 0])
        win.play(Write(t), FadeIn(cap("Table([[1,2],[3,4]])", t)), run_time=1.3)

        # —— get_cell: セルのポリゴンを取得して単独でスタイルを変更 ——
        cell = t.get_cell((1, 2))   # "pos" パラメータ
        win.play(cell.animate.set_fill(RED, 0.45), run_time=1.2)
        c1 = Text("get_cell((1, 2)) -> Polygon",
                  font_size=18, color=GREY_B).move_to([0, -1.5, 0])
        win.play(FadeIn(c1), run_time=0.9)

        # —— get_highlighted_cell: 「既にハイライト済み」の背景ブロックを直接取得 ——
        hl = t.get_highlighted_cell((2, 2), color=TEAL)   # "pos / color" パラメータ
        win.play(FadeIn(hl), run_time=1.0)
        newc = Text("get_highlighted_cell((2, 2), TEAL)",
                    font_size=18, color=GREY_B).move_to([0, -2.1, 0])
        win.play(FadeIn(newc), run_time=0.9)
        win.play(Wait(1.6))   # 結果を見るために待つ
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 3: create —— テーブルの整列された出現アニメーション ========
```

このコードの動作: 前の項目と同じシーンの後半です — `hl = t.get_highlighted_cell((2, 2), color=TEAL)` が右下のセルの背景ブロックを取得し、`win.play(FadeIn(hl))` が表示させます。返されるのは通常の mobject なので、先に `hl.set_opacity(0)` を行って後からアニメーションさせることもできます。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-getcell.mp4" controls width="560"></video>

> 注意: 返されるオブジェクトは自動的にテーブルに**追加されません** — ハイライトをテーブルと一緒に変形させるには `t.add(hl)` を行ってください。一時的に表示するだけなら直接 `FadeIn` します。

### `Table.create`

```python
def create(self, lag_ratio: float = 1, line_animation: Callable[[VMobject | VGroup], Animation] = Create, label_animation: Callable[[VMobject | VGroup], Animation] = Write, element_animation: Callable[[VMobject | VGroup], Animation] = Create, entry_animation: Callable[[VMobject | VGroup], Animation] = FadeIn, **kwargs) -> AnimationGroup:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `lag_ratio` | `float` | `1` | グループ (線 / ラベル / セル) 間の遅延比率。サンプルの `0.15` はほぼ同時に表示させます |
| `line_animation` | `class` | `Create` | グリッド線の出現アニメーション。サンプルでは `Write` に切り替えます |
| `label_animation` | `class` | `Write` | 行・列ラベルの出現アニメーション |
| `element_animation` | `class` | `Create` | セル内容の出現アニメーション |
| `entry_animation` | `class` | `FadeIn` | セル全体のエントリーのアニメーション |
| `**kwargs` | `Any` | — | 内部の `AnimationGroup` に渡されます (例: `run_time=`) |

**`AnimationGroup`** を返し、直接 `win.play(...)` に渡せます — `Create(table)` よりも「線が先、その後書き込み」という層状の感覚が得られます。

#### サンプル: デフォルトの `create()` と `create(lag_ratio=0.15, line_animation=Write)`

```python
from real_time_manim import (
    Scene, Table, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.4, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class CreateDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という RTM ウィンドウにバインド
        title = Text("14b-Table.create", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書く

        # —— デフォルトの create(): 線は Create、ラベルは Write、要素は Create、エントリーは FadeIn ——
        t1 = Table([["a", "b"], ["c", "d"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t1.scale(0.8).move_to([0, 0.8, 0])
        win.play(t1.create(), FadeIn(cap("create() (default animation)", t1)), run_time=2.0)

        # —— lag_ratio / line_animation / label_animation は置き換え可能 ——
        t2 = Table([["1", "2"], ["3", "4"]], include_outer_lines=True,
                   element_to_mobject=Text, element_to_mobject_config={"font_size": 32})
        t2.scale(0.8).move_to([0, -1.8, 0])
        win.play(FadeOut(t1),
                 t2.create(lag_ratio=0.15, line_animation=Write),   # "lag_ratio / line_animation" パラメータ
                 FadeIn(cap("create(lag_ratio=0.15, line_animation=Write)", t2)), run_time=2.0)
        win.play(Wait(1.6))   # 結果を見るために待つ
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 最初のテーブルは単純に `win.play(t1.create())` で、デフォルトの「線 → ラベル → セル」の順序を示します。2番目のテーブルは `t2.create(lag_ratio=0.15, line_animation=Write)` に切り替えます — `lag_ratio` を下げるとグループがほぼ同時に開始し、線は `Write` の書き込み感が得られます。2つの違いは非常に明確です。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/14b-Table-Methods-create.mp4" controls width="560"></video>

> 注意: `create()` はテーブル自身ではなく**アニメーショングループ**を返します — テーブルオブジェクトは先に構築しておく必要があります (`win.play` の前にテーブルをシーンに `add` しないでください。二重に表示されます)。

---

関連: [テーブル](14-Tables.md) · [行列](13-行列.md) · [テキスト](08-テキスト.md)
