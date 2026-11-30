# コードブロック

`Code` はソースコードを **シンタックスハイライト付き** のコードブロック（Pygments ベース、50 のカラースキーム）に描画し、画面上に表示します。2 つの関数それぞれにサンプルがあります。

> **構築方法は 2 通りあります**: `code_string=` はソース文字列を直接受け取ります（すべてのサンプルで使用）。`code_file=` はファイルパスを受け取ります（ファイルを読み込みます）。どちらか一方を選んでください。`language` を省略するとファイル拡張子から推測されるため、文字列で構築する場合は明示的に書くのが良いでしょう。

## 引数

### `Code`

```python
def __init__(self, code_file: StrPath | None = None, code_string: str | None = None, language: str | None = None, formatter_style: str | Style = "vim", tab_width: int = 4, add_line_numbers: bool = True, line_numbers_from: int = 1, background: Literal["rectangle", "window"] = "rectangle", background_config: dict | None = None, paragraph_config: dict | None = None) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `code_file` | `str \| Path \| None` | `None` | ソースとしてファイルを読み込みます。`code_string` の代わりとなります。 |
| `code_string` | `str \| None` | `None` | ソース文字列を直接指定します（サンプルではこれを使用。改行には `\n`、インデントには `\t`）。 |
| `language` | `str \| None` | `None` | シンタックスハイライト用の言語名（`"python"`、`"javascript"` など）。省略した場合はファイル拡張子から推測されます。 |
| `formatter_style` | `str \| Style` | `"vim"` | カラースキーム。サンプルでは `"vim"` / `"monokai"` を使用。選択肢は `Code.get_styles_list()` を参照してください。 |
| `tab_width` | `int` | `4` | タブ幅（`\t` 1 つの文字数）。サンプルでは `8` を使用。 |
| `add_line_numbers` | `bool` | `True` | 行番号を表示するかどうか。 |
| `line_numbers_from` | `int` | `1` | 開始行番号。サンプルでは `10` から始まります。 |
| `background` | `"rectangle" \| "window"` | `"rectangle"` | 背景スタイル。`rectangle` はフラットなカラーブロック、`window` はタイトルバー付きのウィンドウのように見えます。 |
| `background_config` | `dict \| None` | `None` | 背景矩形に渡されるスタイル（例: `{"stroke_color": TEAL, "fill_opacity": 0.3}`） |
| `paragraph_config` | `dict \| None` | `None` | 内部の `Paragraph` に渡される設定（例: フォント） |

`Code`（`VGroup`：背景と各行のテキスト）を返します。`scale`/`move_to` で全体として操作したり、行ごとにサブオブジェクトを取り出して個別に色を付けることができます。

#### サンプル: 言語 / 行番号 / タブ / 背景スタイル / カラースキーム / 両方の設定

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class CodeDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("11-Code", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く

        # —— code_string + language: デフォルト tab_width=4、行番号オン、矩形背景 ——
        c1 = Code(code_string="def f(x):\n    return x ** 2\n\nprint(f(3))",
                  language="python")   # "code_string / language" パラメータ
        c1.scale(0.75).move_to([0, 0.9, 0])
        win.play(Write(c1), FadeIn(cap('language="python"', c1)), run_time=0.8)

        # —— tab_width / add_line_numbers / line_numbers_from ——
        c2 = Code(code_string="a = 1\nif a:\n\tprint(a)",
                  language="python", tab_width=8,   # "tab_width" パラメータ
                  add_line_numbers=True, line_numbers_from=10)   # "add_line_numbers / line_numbers_from" パラメータ
        c2.scale(0.75).move_to([-3.6, -1.9, 0])
        win.play(Write(c2), FadeIn(cap("tab_width=8, line numbers from 10", c2)), run_time=0.7)

        # —— background="window" + formatter_style: ウィンドウスタイルの背景とカラースキーム ——
        c3 = Code(code_string="x = [1, 2, 3]\nprint(sum(x))",
                  language="python", background="window",   # "background" パラメータ
                  formatter_style="monokai")   # "formatter_style" パラメータ
        c3.scale(0.75).move_to([3.4, -1.9, 0])
        win.play(Write(c3), FadeIn(cap('background="window", style="monokai"', c3)), run_time=0.7)

        # —— background_config / paragraph_config: スタイルを渡す ——
        c4 = Code(code_string="s = 'hi'",
                  language="python",
                  background_config={"stroke_color": TEAL, "fill_opacity": 0.3},   # "background_config" パラメータ
                  paragraph_config={"font": "monospace"})   # "paragraph_config" パラメータ
        c4.scale(0.75).move_to([0, -3.2, 0])
        win.play(Write(c4), run_time=0.6)
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2: Code.get_styles_list —— 利用可能なカラースキーム =====
```

このコードの動作: 4つのコードブロックはそれぞれ、1つのパラメータグループを示しています。

- 1つ目は最もシンプルな `language="python"`（デフォルトでタブ幅4、行番号オン、矩形背景）。
- 左下は `tab_width` を 8 に設定し、行番号を 10 から開始します。
- 右下は `background="window"` と `formatter_style="monokai"` を組み合わせ、ウィンドウスタイルのベースとダークスキームを明確に示しています。
- 最後のブロックは `background_config`（ティールのストローク、塗り0.3）と `paragraph_config`（等幅フォント）の両方を渡しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-code.mp4" controls width="560"></video>

> 注意: `code_string` 内の行のインデントはスペースか `\t` のどちらかに統一してください。混在させると `tab_width` が「機能していない」ように見えます。`background="window"` はタイトルバーを追加し、`rectangle` よりも高さを取るため、レイアウト時には少し余分なスペースを確保してください。

### `Code.get_styles_list`

```python
def get_styles_list() -> list[str]:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| （引数なし） | — | — | 利用可能なすべてのカラースキーム名を返します（現在50種類。例: `vim`、`monokai`、`friendly` など）。 |

これは **クラスメソッド** です。`Code.get_styles_list()` として直接呼び出します。`formatter_style` が受け付ける値のリストを返します。

#### サンプル: 最初の6つをリスト表示 + 同じコードを3つのカラースキームで表示

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Code, Text, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    Create, FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class StylesDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを"win"という名前のRTMウィンドウにバインド
        title = Text("11-Code.get_styles_list", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書く

        styles = Code.get_styles_list()   # "get_styles_list()" メソッド: 利用可能なすべてのカラースキーム名を返す
        # —— 最初の6つの名前が1つずつ画面に表示される（通常の数よりはるかに多いことも示す） ——
        names = VGroup(*[Text(s, font_size=22, color=GREY_B) for s in styles[:6]])
        names.arrange(DOWN, buff=0.18).move_to([-4.2, 0.4, 0])
        cnt = Text("%d styles" % len(styles), font_size=24, color=TEAL).next_to(names, DOWN, buff=0.4)
        win.play(FadeIn(names), FadeIn(cnt), run_time=0.7)

        # —— 同じコードブロックを3つのスタイルで表示し、違いを一目で確認する ——
        for i, style in enumerate(("vim", "monokai", "friendly")):
            code = Code(code_string="def f(x):\n    return x ** 2",
                        language="python", formatter_style=style)   # "formatter_style" パラメータ
            code.scale(0.6).move_to([0.6 + (i % 2) * 3.2, 0.9 - i * 1.9, 0])
            win.play(Write(code), FadeIn(cap(style, code, buff=0.2, size=16)), run_time=0.6)
        win.play(Wait(0.5))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 左側には `get_styles_list()` の最初の6つの名前が列に並び、その下に合計（現在50）が表示されます。右側には同じPythonコードが3つの `formatter_style`（`vim`、`monokai`、`friendly`）で描画され、カラースキームの違いが一目でわかります。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/11-Code-Blocks-styles.mp4" controls width="560"></video>

> 注意: `get_styles_list()` が返すリストは Pygments のバージョンによって変わります。ハードコーディングする前に一度メソッドを実行して名前が存在することを確認してください。サンプルでは画面全体を埋めないように最初の6つだけを表示しています。

---

関連: [Text](08-Text.md) · [LaTeX](09-LaTeX.md) · [Tables](14-Tables.md)