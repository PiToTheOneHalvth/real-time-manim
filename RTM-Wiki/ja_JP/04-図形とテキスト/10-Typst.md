# Typst

RTM には **Typst** のレンダリングパスが組み込まれています。LaTeX をインストールせずに数式やテキストを組版できます。3つのサンプルは `Typst` (コンテンツ全体のブロックを組版)、`TypstMath` (数式のみを記述)、そして `MathTex` の **自動ルーティング** (通常どおり LaTeX を書くと内部で Typst 組版に変換される) です。

> **RTM限定**: `Typst` / `TypstMath` は RTM の組版クラスです。ManimCE 0.21 には `TypstMath` が**ありません**。したがって、このセクションの3つのサンプルはすべて **RTM のみのレンダリング**です (ManimCE 版は存在しません)。
>
> **初回レンダリングはコンパイラを待ちます**: コールドキャッシュの場合、Typst (またはフォールバックの LaTeX) のコンパイルには数百ミリ秒から1〜2秒かかります。可視ウィンドウがある場合、RTM は小さな「式をコンパイル中」という通知をポップアップ表示します ([クイックスタート](../00-はじめに/02-クイックスタート.md) 参照)。ハングではありません。

## 引数

### `Typst`

```python
def __init__(self, typst_code: str, *, font_size: float = 48, typst_preamble: str = "", color: ParsableManimColor | None = None, stroke_width: float | None = None, font_paths: list[str | Path] | None = None, track_baselines: bool = False, should_center: bool = True, height: float | None = None) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `typst_code` | `str` | required | Typst ソース。数式は `$...$` の中に記述します (例: `"The area is\n$ pi r^2 $"`) |
| `font_size` | `float` | `48` | フォントサイズ。サンプルでは 40 / 36 を使用 |
| `typst_preamble` | `str` | `""` | ソースに**前置される定義** (`#set`, `#let` など)。サンプルではテキストサイズの設定に使用 |
| `color` | `ManimColor \| None` | `None` | 全体の色。サンプルでは `TEAL` を使用 |
| `stroke_width` | `float \| None` | `None` | ストローク幅。サンプルでは `1` を使用 |
| `font_paths` | `list \| None` | `None` | 追加のフォントディレクトリ (カスタムフォント用) |
| `track_baselines` | `bool` | `False` | ベースライン上にレイアウトするかどうか (複数行テキストに便利) |
| `should_center` | `bool` | `True` | 結果を原点に中央配置するかどうか。サンプルでは `False` で元の位置を保持 |
| `height` | `float \| None` | `None` | 指定された高さにスケール (`font_size` の代替) |

#### サンプル: フォントサイズ / 色とストローク / プリアンブル / 中央配置なし + 高さ

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" を RTMウィンドウ "win" にバインド
        title = Text("10-Typst", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを描画

        # —— デフォルト: font_size=48、中央配置。Typst構文 ($...$ は数式) ——
        t1 = Typst("The area is\n$ pi r^2 $", font_size=40).move_to([0, 1.4, 0])   # "typst_code / font_size" パラメータ
        win.play(Write(t1), FadeIn(cap("Typst(...font_size=40)", t1)), run_time=1.3)

        # —— color / stroke_width: 全体の色とストローク ——
        t2 = Typst("bold text #text(fill: red)[red]", font_size=40,
                   color=TEAL, stroke_width=1).move_to([0, -0.2, 0])   # "color / stroke_width" パラメータ
        win.play(Write(t2), FadeIn(cap("color=TEAL, stroke_width=1", t2)), run_time=1.3)

        # —— typst_preamble: ブロック全体に定義を前置 (ここでは色を定義) ——
        t3 = Typst("#let hot = rgb(\"#ff6600\")\nA #text(fill: hot)[hot] word",
                   font_size=36, typst_preamble='#set text(size: 12pt)')   # "typst_preamble" パラメータ
        t3.move_to([0, -1.8, 0])
        win.play(Write(t3), FadeIn(cap("typst_preamble definitions", t3)), run_time=1.3)

        # —— should_center / height: 中央配置なし、高さでスケール ——
        t4 = Typst("H", font_size=72, should_center=False, height=1.2)   # "should_center / height" パラメータ
        t4.move_to([4.6, 1.4, 0])
        win.play(Write(t4), FadeIn(cap("height=1.2", t4)), run_time=1.2)
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル2: TypstMath —— 数式のみを記述 =============
```

このコードの動作: 4つの `Typst` オブジェクトがあり、それぞれパラメータのグループを示しています。

- 1つ目は最もシンプルな Typst テキストです (`$pi r^2$` は数式)。
- 2つ目は `color=TEAL` と `stroke_width=1` を追加しています。
- 3つ目は `typst_preamble` を使用して最初に `#set text(size: 12pt)` を記述し、本文中の `#text(fill: hot)[hot]` を有効にしています。
- 右上は `should_center=False` と `height=1.2` を設定し、原点に戻らずにスケールされた結果のみを表示します。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typst.mp4" controls width="560"></video>

> 注意: Typst の数式は `$...$` で囲みます (文字列内で対で記述する必要がある LaTeX の `$` とは異なります)。また、`#let` で定義した色などは `typst_preamble` か本文の前に置く必要があります。`height` と `font_size` の両方が指定された場合は `height` が優先されます。

### `TypstMath`

```python
def __init__(self, math_expression: str, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `math_expression` | `str` | required | 数式のみを記述します (内部で `$ ... $` にラップされます)。サンプルでは `sum_(i=1)^n i = (n(n+1))/2`, `mat(1, 2; 3, 4)` を使用 |
| `**kwargs` | `Any` | — | `Typst` に渡されます (`font_size` / `color` / `stroke_width` など)。サンプルでは `color=ORANGE` を指定 |

#### サンプル: 総和 / 積分 / 行列 / 平方根

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class TypstMathDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" を RTMウィンドウ "win" にバインド
        title = Text("10-TypstMath", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを描画

        # —— デフォルト: 式を直接記述 (自動的に $ ... $ にラップされます) ——
        m1 = TypstMath("sum_(i=1)^n i = (n(n+1))/2", font_size=44).move_to([0, 1.4, 0])   # "math_expression" パラメータ
        win.play(Write(m1), FadeIn(cap("TypstMath(display sum formula)", m1)), run_time=1.5)

        # —— 残りのパラメータは Typst に渡されます: color / font_size ——
        m2 = TypstMath("integral_0^1 x^2 dif x = 1/3", font_size=44,
                       color=ORANGE).move_to([0, -0.4, 0])   # "**kwargs (color)" パラメータ
        win.play(Write(m2), FadeIn(cap("color=ORANGE", m2)), run_time=1.5)

        # —— 分数 / 平方根 / 行列 ——
        m3 = TypstMath("mat(1, 2; 3, 4)", font_size=40).move_to([-3.4, -2.2, 0])
        m4 = TypstMath("sqrt(2) approx 1.414", font_size=40).move_to([2.6, -2.2, 0])
        win.play(Write(m3), FadeIn(cap("mat(1, 2; 3, 4)", m3)), run_time=1.3)
        win.play(Write(m4), FadeIn(cap("sqrt(2)", m4)), run_time=1.3)
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる


# ===== サンプル3: 自動ルーティング —— MathTex は RTM 内部で Typst を経由 =
```

このコードの動作:

- 上は総和の式です (デフォルトサイズ 44)。
- 中央は `color=ORANGE` を指定した定積分です (パラメータが渡されます)。
- 下段では、左に `mat(1, 2; 3, 4)` が行列を組み、右に `sqrt(2) approx 1.414` が Typst の数学関数構文 (`mat` / `sqrt` / `integral` / `approx`) を示しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-typstmath.mp4" controls width="560"></video>

> 注意: Typst の数式構文は LaTeX とは異なります (`\sqrt{x}` ではなく `sqrt(x)`、分数は `a/b`、行列は `mat(...)`)。`TypstMath` 内では自分で `$` を書かないでください。書くと二重にネストされます。

### 自動ルーティング: `MathTex` で通常どおり LaTeX を記述

```python
MathTex(r"\frac{a}{b} + \sqrt{x}")   # RTM 内部で Typst 組版に変換されます
```

| 項目 | 説明 |
| --- | --- |
| `MathTex` | LaTeX と同様に記述します (`\frac`, `\sqrt` など)。RTM は内部で **Typst に変換** するため、ローカルに LaTeX をインストールする必要はありません。 |
| Part interface | `MathTex` のパーツの色付け / 取得 (`set_color_by_tex`, `get_part_by_tex` など) は通常どおり動作します。[MathTex の部分メソッド](09b-MathTex-の部分メソッド-リスト-タイトル.md) を参照してください。 |
| `TypstMath` counterpart | 同じ式を Typst 構文で記述したもの (`a/b + sqrt(x)`)。形と位置も同じです。 |

#### サンプル: 同じ式での `MathTex` / `TypstMath` の並置 / パーツの色付け

```python
from real_time_manim import (
    Scene, Typst, TypstMath, MathTex, Text,
    BLUE, GREEN, RED, ORANGE, YELLOW, TEAL, GREY_B,
    UP, DOWN, LEFT, RIGHT,
    FadeIn, FadeOut, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
def cap(text, mob, buff=0.35, color=GREY_B, size=18):
    return Text(text, font_size=size, color=color).next_to(mob, DOWN, buff=buff)

class AutoRouteDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTMウィンドウを作成
        win.scene = self   # manimシーン "self" を RTMウィンドウ "win" にバインド
        title = Text("10-Typst autoroute", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=0.9)   # タイトルを描画

        # —— MathTex は通常どおり LaTeX を記述。RTM が内部で Typst 組版に変換 (ローカル LaTeX 不要) ——
        mt = MathTex(r"\frac{a}{b} + \sqrt{x}").move_to([0, 1.0, 0])   # "MathTex (自動ルーティング)" パラメータ
        win.play(Write(mt), FadeIn(cap("MathTex(\\frac{a}{b}+\\sqrt{x})", mt)), run_time=1.5)

        # —— 同じ式を TypstMath で記述。形と位置も同じ ——
        tm = TypstMath("a/b + sqrt(x)", font_size=48).move_to([0, -0.6, 0])
        win.play(Write(tm), FadeIn(cap("TypstMath(a/b + sqrt(x))", tm)), run_time=1.5)

        # —— MathTex のパーツ色付けなどのインターフェースは通常どおり動作 ——
        mt2 = MathTex(r"E = mc^2").move_to([0, -2.2, 0])
        mt2[0].set_color(YELLOW)
        win.play(Write(mt2), FadeIn(cap("MathTex part colouring as usual", mt2)), run_time=1.5)
        win.play(Wait(1.6))   # 結果を見るために待機
        win.close()   # RTMウィンドウを閉じる
```

このコードの動作: 上では `MathTex(r"\frac{a}{b} + \sqrt{x}")` が LaTeX を記述し、下では `TypstMath("a/b + sqrt(x)")` が同じ式を記述します。2つの組版結果はほぼ同じです。つまり、RTM 内部では LaTeX 構文が Typst に変換されます。最後に、`mt2[0].set_color(YELLOW)` を適用した `MathTex(r"E = mc^2")` がパーツに色を付け、パーツインターフェースが依然として機能することを示しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/10-Typst-autoroute.mp4" controls width="560"></video>

> 注意: 自動ルーティングは **一般的な LaTeX コマンド** に対して機能しますが、ごく一部のマクロ (カスタム `\newcommand`、複雑な `tikz` スタイルなど) には同等のものがないため、組版できない場合は `TypstMath` に切り替えて Typst 構文を直接記述してください。

---

関連: [LaTeX](09-LaTeX.md) · [テキスト](08-テキスト.md) · [MathTex の部分メソッド、リスト、タイトル](09b-MathTex-の部分メソッド-リスト-タイトル.md)
