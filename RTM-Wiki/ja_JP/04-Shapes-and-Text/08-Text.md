# テキスト

3つのテキストクラス `Text` / `MarkupText` / `Paragraph` と、`register_font` (フォントファイルを一時的に登録する)。それぞれ1つずつ、計4つのサンプル。

> **`remove_invisible_chars` は利用できません**: 現在のバージョンでは `real_time_manim` からこの関数がエクスポートされていません (`from real_time_manim import remove_invisible_chars` とすると `ImportError` が直接発生します)。不可視文字を除去する必要がある場合は、グリフ単位でフィルタリングしてください。

## パラメータ

### `Text`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = 48, line_spacing: float = -1, font: str = "", slant: str = "NORMAL", weight: str = "NORMAL", t2c: dict | None = None, t2f: dict | None = None, t2w: dict | None = None, t2s: dict | None = None, disable_ligatures: bool = False, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `text` | `str` | required | テキスト内容。`\n` で改行 |
| `font` | `str` | `""` (default font) | フォントファミリー名。サンプルでは `"Arial"` を使用 |
| `font_size` | `float` | `48` | フォントサイズ。サンプルでは 40 / 34 を使用 |
| `weight` | `str` | `"NORMAL"` | フォントウェイト。サンプルでは `"BOLD"` を使用 |
| `slant` | `str` | `"NORMAL"` | 斜体 (イタリック)。サンプルでは `"ITALIC"` を使用 |
| `color` | `ManimColor \| None` | `None` | 全体の色。サンプルでは `TEAL` を使用 |
| `line_spacing` | `float` | `-1` (automatic) | 行間。サンプルでは `1.2` を使用 |
| `t2c` | `dict \| None` | `None` | 部分文字列 → 色 (`{"red": RED}`) |
| `t2f` / `t2w` / `t2s` | `dict \| None` | `None` | 部分文字列 → フォント / ウェイト / 斜体 |
| `fill_opacity` / `stroke_width` | `float` | `1` / `0` | 塗りとストローク |

#### サンプル: フォント / フォントサイズ / ウェイト / 斜体 / 行間 / 部分文字列ごとの色

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TextDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("08-Text", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書き出す

        # —— デフォルト: テキスト1行 ——
        t1 = Text("Hello RTM").move_to([0, 1.6, 0])   # "text" パラメータ
        win.play(Write(t1), FadeIn(cap('Text("Hello RTM")', t1)), run_time=0.6)

        # —— font / font_size / weight / slant ——
        t2 = Text("Arial 40 bold italic", font="Arial", font_size=40,
                  weight="BOLD", slant="ITALIC").move_to([0, 0.5, 0])   # "font / font_size / weight / slant" パラメータ
        win.play(Write(t2), FadeIn(cap('font="Arial" weight=BOLD slant=ITALIC', t2)), run_time=0.7)

        # —— color / line_spacing: 2行のテキストの全体色と行間 ——
        t3 = Text("first line\nsecond line", font_size=34, color=TEAL,
                  line_spacing=1.2).move_to([0, -1.0, 0])   # "color / line_spacing" パラメータ
        win.play(Write(t3), FadeIn(cap("color=TEAL, line_spacing=1.2", t3)), run_time=0.7)

        # —— t2c: 特定の部分文字列を個別に色付け ——
        t4 = Text("red green blue", font_size=34,
                  t2c={"red": RED, "green": GREEN, "blue": BLUE}).move_to([0, -2.3, 0])   # "t2c" パラメータ
        win.play(Write(t4), FadeIn(cap('t2c={"red": RED, …}', t4)), run_time=0.7)
        win.play(Wait(0.5))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2: MarkupText —— Pangoマークアップテキスト ==========================
```

このコードの動作: 4行のテキストそれぞれが1つのパラメータグループを示します。

- 1行目はデフォルトのテキストです。
- 2行目では `font="Arial"`、`font_size=40`、`weight="BOLD"`、`slant="ITALIC"` を同時に指定しています。
- 3行目は2行のテキストで、`color=TEAL` と `line_spacing=1.2` を使って行間を示します。
- 4行目は `t2c` を使って `red`/`green`/`blue` の単語をそれぞれ赤、緑、青に色付けします。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-text.mp4" controls width="560"></video>

> 注意: `t2c`/`t2f`/`t2w`/`t2s` のキーは **部分文字列** で、出現順にマッチします。`line_spacing=-1` は「自動」を意味し、明示的な正の数のみが倍率として扱われます。

### `MarkupText`

```python
def __init__(self, text: str, fill_opacity: float = 1, stroke_width: float = 0, color: ParsableManimColor | None = None, font_size: float = DEFAULT_FONT_SIZE, line_spacing: float = -1, font: str = "", slant: str = NORMAL, weight: str = NORMAL, justify: bool = False, gradient: Iterable[ParsableManimColor] | None = None, tab_width: int = 4, height: int | None = None, width: int | None = None, should_center: bool = True, disable_ligatures: bool = False, warn_missing_font: bool = True, **kwargs: Any) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `text` | `str` | required | Pangoマークアップテキスト。サンプルでは `<b>` / `<i>` のみ使用 |
| `font_size` | `float` | `48` | フォントサイズ。サンプルでは 36 / 32 / 30 を使用 |
| `color` | `ManimColor \| None` | `None` | 全体の色。サンプルでは `TEAL` を使用 |
| `line_spacing` | `float` | `-1` | 行間。サンプルでは `1.4` を使用 |
| `font` / `weight` / `slant` | `str` | default / `NORMAL` | `Text` と同じ |
| `justify` | `bool` | `False` | Pangoで両端揃え (複数行) |
| `gradient` | `Iterable[color] \| None` | `None` | 文字列全体のカラーグラデーション |
| `height` / `width` | `int \| None` | `None` | テキストを指定サイズにボックス化 (`should_center` が中央揃えを制御) |
| `tab_width` | `int` | `4` | `\t` あたりのスペース数 |
| `warn_missing_font` | `bool` | `True` | `font` が読み込めない場合に警告 |

#### サンプル: `<b>`/`<i>` / 全体色 / 行間

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class MarkupDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("08-MarkupText", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書き出す

        # —— マークアップ構文: <b> / <i> / <span foreground=…> ——
        m1 = MarkupText('<b>bold</b> and <i>italic</i>',
                        font_size=36).move_to([0, 1.3, 0])   # "text" パラメータ (Pangoマークアップ)
        win.play(Write(m1), FadeIn(cap('MarkupText("<b>…</b> <i>…</i>")', m1)), run_time=0.8)

        # —— color / font_size: 全体色とフォントサイズ (マークアップ内の色が優先) ——
        m2 = MarkupText('colored markup text',
                        font_size=32, color=TEAL).move_to([0, 0.0, 0])   # "color / font_size" パラメータ
        win.play(Write(m2), FadeIn(cap("color=TEAL", m2)), run_time=0.8)

        # —— line_spacing / justify: 複数行と配置 ——
        m3 = MarkupText("line one\nline two is longer", font_size=30,
                        line_spacing=1.4).move_to([0, -1.5, 0])   # "line_spacing" パラメータ
        win.play(Write(m3), FadeIn(cap("line_spacing=1.4", m3)), run_time=0.8)
        win.play(Wait(0.5))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル3: Paragraph —— 複数のテキストブロックを1行ずつ整列 ===
```

このコードの動作: 1行目では `<b>` と `<i>` タグで太字と斜体を実現し、2行目では文字列全体に `TEAL` を適用、3行目は2行のテキストに `line_spacing=1.4` を指定して行間を広げています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-markup.mp4" controls width="560"></video>

> 注意: RTMはPango→SVG経路でマークアップを解析しますが、**`<span foreground=…>` のような属性は解析に失敗します** (`ElementTree.ParseError: no element found`。そのためサンプルでは `<b>`/`<i>` のみ使用)。個別に色を付けるには、文字列全体に `color` を指定するか、`Text` の `t2c` を使用してください。

### `Paragraph`

```python
def __init__(self, *text: str, line_spacing: float = -1, alignment: str | None = None, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*text` | `str...` | required | 各位置引数が1つのブロック。サンプルでは 3ブロック / 2ブロックを使用 |
| `line_spacing` | `float` | `-1` | ブロック間の間隔。サンプルでは `0.6` を使用 |
| `alignment` | `str \| None` | `None` | ブロック全体の配置 (`left`/`center`/`right`)。サンプルでは `"left"` / `"center"` を使用 |
| `**kwargs` | `Any` | — | テキストに渡される (`font_size` / `color` / `font`)。サンプルでは `color=ORANGE, font="Arial"` を使用 |

#### サンプル: 左揃えの3ブロック / ブロック間隔0.6 / 色とフォントの透過

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ParagraphDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("08-Paragraph", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書き出す

        # —— 各位置引数が1つのブロック。alignment がブロック全体を制御 ——
        p1 = Paragraph("first paragraph", "second paragraph", "third",
                       alignment="left", font_size=32).move_to([-0.6, 0.9, 0])   # "*text / alignment" パラメータ
        win.play(Write(p1), FadeIn(cap('alignment="left"', p1)), run_time=0.8)

        # —— line_spacing: ブロック間の間隔 ——
        p2 = Paragraph("tight", "spacing", line_spacing=0.6,
                       alignment="center", font_size=32).move_to([-0.6, -1.4, 0])   # "line_spacing" パラメータ
        win.play(Write(p2), FadeIn(cap("line_spacing=0.6", p2)), run_time=0.8)

        # —— **kwargs の透過: 色 / フォント ——
        p3 = Paragraph("colored", "paragraph", font_size=32, color=ORANGE,
                       font="Arial").move_to([2.6, -1.4, 0])   # "**kwargs (color / font)" パラメータ
        win.play(Write(p3), FadeIn(cap("color=ORANGE, font=Arial", p3)), run_time=0.8)
        win.play(Wait(0.5))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル4: register_font —— フォントファイルを一時的に登録 ========
```

このコードの動作: 左上には `alignment="left"` の3つのテキストブロックが並びます。その下の2つは `line_spacing` を0.6に詰めて中央揃えに切り替え、右側の2つ目のブロックは `**kwargs` で `color=ORANGE` と `font="Arial"` をブロック全体に渡しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-paragraph.mp4" controls width="560"></video>

> 注意: `alignment` は各ブロック個別ではなく **ブロック全体** を揃えます。ブロック間の間隔は `\n` ではなく `line_spacing` で制御します (`\n` は同一ブロック内での改行になります)。

### `register_font` ✅

```python
@contextmanager
def register_font(font_file: str | Path) -> Iterator[None]:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `font_file` | `str \| Path` | required | フォントファイルへのパス。サンプルでは `C:\Windows\Fonts\arial.ttf` を使用 |

**コンテキストマネージャ**: `with register_font(path):` ブロック内で登録すると、そのブロック内で作成された `Text` はそのフォントファミリー名でそのフォントを使用できます。

#### サンプル: `with` ブロック内での登録 + ブロック外での再利用 + 未登録時のフォールバック

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, Text, MarkupText, Paragraph, register_font,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class RegisterFontDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   # RTMウィンドウを作成
        win.scene = self   # "self" という名前のmanimシーンを "win" という名前のRTMウィンドウにバインド
        title = Text("08-register_font", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.4)   # タイトルを書き出す

        # —— 使い方: withブロック内でフォントファイルを登録。そのブロック内で作成したTextはそのファミリー名を使える ——
        font_file = r"C:\Windows\Fonts\arial.ttf"   # "font_file" パラメータ: フォントファイルへのパス
        with register_font(font_file):   # "font_file" パラメータ
            t1 = Text("Registered: Arial", font="Arial", font_size=44).move_to([0, 0.9, 0])
            win.play(Write(t1), FadeIn(cap("with register_font(arial.ttf): Text(..., font=\"Arial\")", t1)), run_time=0.8)

        # —— ブロック外で同じファミリー名: 既にフォントキャッシュにあるため、引き続きレイアウトされる ——
        t2 = Text("outside the with-block", font="Arial", font_size=36,
                  color=TEAL).move_to([0, -0.8, 0])
        win.play(Write(t2), FadeIn(cap("same family name outside the block", t2)), run_time=0.8)

        # —— 登録なしの対照ケース: システムに存在しないファミリー名は警告しフォールバック ——
        t3 = Text("fallback family", font_size=36, color=GREY_B).move_to([0, -2.2, 0])
        win.play(Write(t3), FadeIn(cap("an unregistered family falls back to the default font", t3)), run_time=0.8)
        win.play(Wait(0.5))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: `with register_font(r"C:\Windows\Fonts\arial.ttf"):` 内で `font="Arial"` の行がレイアウトされます。`with` ブロックを抜けた後も同じファミリー名はレイアウトされます (フォントキャッシュが既に認識しているため)。最後の行は `font` を省略してデフォルトフォントを対照として使用します。これにより、登録されるのはファミリー名とファイルの対応関係であることがわかります。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/08-Text-registerfont.mp4" controls width="560"></video>

> 注意: 登録は (ファイル名ではなく) **フォントファイル内のファミリー名** で有効になります。`with` ブロックは登録のタイミングにのみ影響し、その後の使用には影響しません (同一プロセス内ではキャッシュされます)。そのため別のプロセスでは再度登録する必要があります。

---

関連: [LaTeX](09-LaTeX.md) · [Typst](10-Typst.md) · [コンテナとグループ化](06-Containers-and-Grouping.md)