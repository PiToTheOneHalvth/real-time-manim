# LaTeX

このセクションでは、本文と数式の混在、分割可能な部分を持つ純粋な数式、最も軽量な単一文字列数式という3つのタイプセッティングクラス `Tex` / `MathTex` / `SingleStringMathTex` を扱います。各クラスにはサンプルが1つ付いています。

> **RTMとManimCEはどちらもLaTeXを経由します**: `Tex` / `MathTex` はマシン上で使用可能なLaTeXディストリビューションが必要です。LaTeXをインストールしたくない場合は、[Typst](10-Typst.md) (`Typst` / `TypstMath`、または単に `MathTex` と書いてRTMに自動ルーティングさせます) を使用してください。
>
> **最初のレンダリングはコンパイラを待ちます**: コールドキャッシュではLaTeXコンパイルに1〜2秒かかることがあります。ウィンドウが表示されている場合、RTMは「数式をコンパイル中」という小さな通知を表示します ([クイックスタート](../00-はじめに/02-クイックスタート.md) 参照)。ハングではありません。

## 引数

### `Tex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, tex_environment: str = "document", **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | 必須 | 本文と数式の混在。数式は `$...$` 内に記述します。例: サンプルの `r"The area is $A = \pi r^2$."` |
| `font_size` | `float` | `48` | フォントサイズ。サンプルでは40 / 48 / 36を使用。 |
| `color` | `ManimColor \| None` | `None` | 全体的な色 (本文と数式が一緒に変化します)。サンプルでは `TEAL` を使用。 |
| `tex_environment` | `str` | `"document"` | 外側のLaTeX環境。サンプルでは `"align*"` (数学環境) に切り替えます。 |

#### サンプル: フォントサイズ / 色 / 環境の切り替え

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを "win"という名前のRTMウィンドウにバインド
        title = Text("09-Tex", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書き込む

        # —— 既定: 本文中の $...$ 内に数式を書く; font_size が全体のサイズを制御する ——
        t1 = Tex(r"The area is $A = \pi r^2$.", font_size=40).move_to([0, 1.5, 0])   # "*tex_strings / font_size" 引数
        win.play(Write(t1), FadeIn(cap("Tex(...font_size=40)", t1)), run_time=1.3)

        # —— color: 全体的な色 (本文と数式が一緒に変化) ——
        t2 = Tex(r"$E = mc^2$", font_size=48, color=TEAL).move_to([0, 0.2, 0])   # "color" 引数
        win.play(Write(t2), FadeIn(cap("color=TEAL", t2)), run_time=1.3)

        # —— tex_environment: 数学環境に切り替える (既定はdocument) ——
        t3 = Tex(r"a + b = c", font_size=36,
                 tex_environment="align*").move_to([0, -1.4, 0])   # "tex_environment" 引数
        win.play(Write(t3), FadeIn(cap('tex_environment="align*"', t3)), run_time=1.3)
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2: MathTex —— 分割可能な部分を持つ純粋な数式 ===========
```

このコードの動作:

- 1つ目は本文混在です (`$A = \pi r^2$` はインライン数式、フォントサイズ40)。
- 2つ目は1つの数式のみを保持し、全体が `TEAL` 色で着色されています。
- 3つ目は `tex_environment` を `"align*"` に切り替えて、同じ内容が数学環境でどのようにレイアウトされるかを確認します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-tex.mp4" controls width="560"></video>

> 注意: `tex_environment="document"` の下では、行を手動で区切るために `\\` を**使用しないでください** (コンパイルに失敗します。テストでは両エンジンで一貫しています)。改行するには、複数の `Tex` オブジェクトに分割するか、`align*`/`gather*` などの環境に切り替えてください。

### `MathTex`

```python
def __init__(self, *tex_strings: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*tex_strings` | `str...` | 必須 | 各位置引数は1つの部分です。 `{{ }}` を使用すると1つの部分を複数に分割できます ([部分メソッド](09b-MathTex-の部分メソッド-リスト-タイトル.md) 参照) |
| `font_size` | `float` | `48` | フォントサイズ。サンプルでは48 / 44を使用。 |
| `color` | `ManimColor \| None` | `None` | 全体的な色。サンプルでは `ORANGE` を使用。 |

#### サンプル: 数式文字列全体 / 明示的な部分の色付け / 全体的なスタイル

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class MathTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを "win"という名前のRTMウィンドウにバインド
        title = Text("09-MathTex", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書き込む

        # —— 既定: 各位置引数は1つの部分; 1つの文字列に複数の $...$ を含められる ——
        m1 = MathTex(r"x^2 + y^2 = z^2", font_size=48).move_to([0, 1.4, 0])   # "*tex_strings" 引数
        win.play(Write(m1), FadeIn(cap("MathTex(r\"x^2 + y^2 = z^2\")", m1)), run_time=1.5)

        # —— 明示的な部分: 各部分は独立したユニットで、後で色付けするのに便利 ——
        m2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=48).move_to([0, 0.0, 0])   # "{{ }}" 部分分割
        m2[0].set_color(RED)
        m2[2].set_color(GREEN)
        m2[4].set_color(BLUE)
        win.play(Write(m2), FadeIn(cap("each part coloured separately", m2)), run_time=1.5)

        # —— color / font_size: 全体的なスタイル ——
        m3 = MathTex(r"\int_0^1 x^2\,dx = \frac{1}{3}", font_size=44,
                     color=ORANGE).move_to([0, -1.6, 0])   # "color / font_size" 引数
        win.play(Write(m3), FadeIn(cap("color=ORANGE, font_size=44", m3)), run_time=1.5)
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル3: SingleStringMathTex —— 単一の数式文字列 ===========
```

このコードの動作: 1つ目は数式文字列全体を直接書き込みます。2つ目は `{{ }}` を使用して `x^2+y^2=z^2` を5つの部分に分割し、`x`/`y`/`z` の部分を赤、緑、青に色付けします。3つ目は定積分で、`color=ORANGE` とフォントサイズ44が指定されています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-mathtex.mp4" controls width="560"></video>

> 注意: `MathTex` の中では `$` を再度記述しません (既に数学モードです)。部分ごとに取得するには、明示的に分割してください。単一の文字列内の `{{ }}` は最初の部分のみを分割するためです (テストでは両エンジンで一貫しています)。

### `SingleStringMathTex`

```python
def __init__(self, tex_string: str, font_size: float = 48, color: ParsableManimColor | None = None, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `tex_string` | `str` | 必須 | **1つ**の文字列のみを受け取り、部分分割は行いません。`Text` / `MathTex` のグリフリーフです |
| `font_size` | `float` | `48` | フォントサイズ。サンプルでは44 / 64を使用。 |
| `color` | `ManimColor \| None` | `None` | 全体的な色。サンプルでは `TEAL` を使用。 |

#### サンプル: 和 / 文字列全体の色付け / フォントサイズの拡大

```python
from real_time_manim import (
    Scene, Tex, MathTex, SingleStringMathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class SingleStringDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # "self"という名前のmanimシーンを "win"という名前のRTMウィンドウにバインド
        title = Text("09-SingleStringMathTex", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを書き込む

        # —— 単一の文字列のみを受け取る: 部分分割なし、最も軽量な数式オブジェクト ——
        s1 = SingleStringMathTex(r"\sum_{i=1}^{n} i = \frac{n(n+1)}{2}",
                                 font_size=44).move_to([0, 1.2, 0])   # "tex_string" 引数
        win.play(Write(s1), FadeIn(cap("SingleStringMathTex(sum)", s1)), run_time=1.5)

        # —— MathTexとの違い: 単一の部分なので、部分ごとに取得できません ——
        s2 = SingleStringMathTex(r"[a, b] = [c, d]", font_size=44,
                                 color=TEAL).move_to([0, -0.4, 0])
        win.play(Write(s2), FadeIn(cap("one object for the whole string (color=TEAL)", s2)), run_time=1.5)

        # —— もう一度font_sizeを変更してスケーリングを確認 ——
        s3 = SingleStringMathTex(r"f(x) = e^{-x^2}", font_size=64).move_to([0, -2.2, 0])
        win.play(Write(s3), FadeIn(cap("font_size=64", s3)), run_time=1.5)
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作:

- 1つ目は和の数式 (サイズ44) です。
- 2つ目は文字列全体を `TEAL` 色で着色します。
- 3つ目は `font_size` を64に上げて比例スケーリングを確認します。3つとも分割するサブパーツのない単一の部分です。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09-LaTeX-singlestring.mp4" controls width="560"></video>

> 注意: `SingleStringMathTex` は3つの中で最も軽量で (グリフリーフの単一レイヤー)、数式を表示するだけで部分分割が不要な場合に適しています。項ごとに色付けするには、`MathTex` を使用して明示的に分割してください。

---

関連: [部分文字列とリスト](09b-MathTex-の部分メソッド-リスト-タイトル.md) · [Typst](10-Typst.md) · [テキスト](08-テキスト.md)
