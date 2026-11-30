# 色（2）：補間とモジュールレベルのツール

[Colors](01-Colors.md) からの続き：`ManimColor` の2色補間、チャンネル別メソッドのクイックテーブル、そして補間／平均／ランダム色選択と色↔float変換関数のバッチを紹介します。すべて `from manim import ...` で利用できます。このページの両方のサンプルはRTMでレンダリングされています（ランダム色のサンプルは固定シードを使用しているため、両エンジンが同じ色を描画します）。

## 引数

### `ManimColor.interpolate`

```python
ManimColor.interpolate(other: Self, alpha: float) -> Self
```

RGBA空間での線形補間：`alpha=0` はself、`alpha=1` は `other` です。グラデーション、値駆動の色付け、アニメーションによる色遷移はすべてこれに依存しています。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `other` | `ManimColor` | 必須 | 目標色。パース可能な任意の色が使えます |
| `alpha` | `float` | 必須 | 補間位置0〜1。0 = self、1 = 目標色、その間は線形 |

> **戻り値**：新しい `ManimColor`（元のオブジェクトは変更されません）。

#### サンプル：`RED → BLUE` の9段階補間バンド

`alpha` は0から1まで9段階に均等分割され、ブロックごとに点灯します。中央のブロックはモジュールレベルの `interpolate_color(...)` 形式に切り替わります — その色は `interpolate` とビット単位で同一です。

```python
from real_time_manim import Scene, Square, Text, VGroup, ManimColor, interpolate_color, \
    RED, BLUE, YELLOW, WHITE, GREY_B, UP, DOWN, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorInterpolateDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        title = Text("01b-interpolate", font_size=34, color=YELLOW).to_edge(UP)   #page title
        win.play(Write(title), run_time=0.5)   #write out the title

        cols = [RED.interpolate(BLUE, i / 8) for i in range(9)]   #alpha evenly divided into 9 steps from 0 to 1
        sq = VGroup(*[Square(side_length=0.85, stroke_width=1).set_fill(c, 1) for c in cols])   #9 color blocks
        sq.arrange(RIGHT, buff=0.12).move_to(UP * 0.55)   #arrange into an interpolation band, left to right
        sq[4].set_fill(interpolate_color(RED, BLUE, 0.5), 1)   #the middle block switches to the function form; the color is bit-identical to interpolate
        lab = Text("RED.interpolate(BLUE, i / 8)", font_size=18, color=GREY_B)
        lab.next_to(sq, UP, buff=0.3)   #label the call above the band
        l0 = Text("alpha=0  RED", font_size=16, color=GREY_B).next_to(sq[0], DOWN, buff=0.22)   #left end = self
        l1 = Text("alpha=1  BLUE", font_size=16, color=GREY_B).next_to(sq[-1], DOWN, buff=0.22)   #right end = target color
        lm = Text("interpolate_color(RED, BLUE, 0.5)", font_size=16, color=WHITE)
        lm.next_to(sq[4], DOWN, buff=0.55)   #the middle block = the same result as the function form
        self.add(lab, l0, l1, lm)   #add the labels to the scene first (the blocks fade in one by one later)
        for m in sq:   #fade in block by block in increasing alpha so the color change is visible
            win.play(FadeIn(m), run_time=0.12)
        win.play(FadeIn(lab), FadeIn(l0), FadeIn(l1), FadeIn(lm), run_time=0.5)   #the three labels fade in
        win.play(Wait(0.6))   #wait 0.6s
        win.close()   #close the RTM window
```

このコードの動作：9つのブロックが赤から青へ `alpha = 0, 1/8, …, 1` で1つずつ点灯します。中央のブロックは意図的に `interpolate_color(RED, BLUE, 0.5)` と書き直されています — 色の違いは見えず、2つの形式が同じ結果を返すことを証明しています。左端は `alpha=0`（元の色）、右端は `alpha=1`（目標色）とラベル付けされ、補間が1刻みずつ進む様子を示しています。

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-interpolate.mp4" controls width="560"></video>

> 注意：`interpolate` は **RGBA** 空間で補間します — 両端の不透明度が異なる場合、中間の `alpha` も線形に変化します。色だけを変えて不透明度を変えたくない場合は、`opacity(...)` と組み合わせてください。

### その他のよく使う `ManimColor` メソッド（クイックテーブル）

演算子 `+ - * / // % **`、`~color`、`int()`、`color[i]`、`==`（インデックスと比較）をサポートします。「掲載済み」とマークされた項目は以下の2つのサンプルで示されています。

| シグネチャ | 頻度 | 意味 |
| --- | --- | --- |
| `to_rgb() -> FloatRGB` | 🟡 | 0〜1のfloat3つ |
| `to_int_rgb() -> IntRGB` | ⚪ | 0〜255のint3つ |
| `to_rgba() -> FloatRGBA` | 🟡 | 0〜1のfloat4つ（アルファ付き） |
| `to_int_rgba() -> IntRGBA` | ⚪ | 0〜255のint4つ |
| `to_rgba_with_alpha(alpha) -> FloatRGBA` | ⚪ | 異なるアルファ値のRGBA配列 |
| `to_int_rgba_with_alpha(alpha) -> IntRGBA` | ⚪ | 同上、int形式 |
| `to_integer() -> int` | ⚪ | `0xRRGGBB` int（アルファは破棄） |
| `to_hsv() -> FloatHSV` | 🟡 | `[h, s, v]`、各0〜1 |
| `to_hsl() -> FloatHSL` | ⚪ | `[h, l, s]`、各0〜1 |
| `invert(with_alpha=False) -> Self` | 🟡 | チャンネル単位の線形反転（新しいオブジェクトを返す）— **サンプル2で掲載** |
| `opacity(opacity) -> Self` | 🟡 | アルファのみ置換し、色は保持 — **サンプル2で掲載** |
| `contrasting(threshold=0.5, light=None, dark=None) -> Self` | 🟡 | 輝度に基づいてペアの中の読みやすい方を返す（デフォルトは白/黒）— 暗背景には白文字、明背景には黒文字 — **サンプル2で掲載** |
| `into(class_type) -> Self` | ⚪ | 別の色空間クラス（例：`HSV`）に変換。内部値は不変 |
| `gradient(colors, length)` | ⚪ | **`NotImplementedError` を発生させる** — 代わりにモジュールレベルの `color_gradient` を使用してください |
| `ManimColorDType` | ⚪ | 内部float dtype。numpyレベルの作業専用 |

### `interpolate_color` / `average_color` / `random_color` / `random_bright_color`

```python
interpolate_color(color1: ManimColorT, color2: ManimColorT, alpha: float) -> ManimColorT
average_color(*colors: ParsableManimColor) -> ManimColor
random_color() -> ManimColor
random_bright_color() -> ManimColor
```

色選択関数はそれぞれ独自の動作をします：

- `interpolate_color(c1, c2, alpha)` は `c1.interpolate(c2, alpha)` の関数形式で、`lambda` に便利です。
- `average_color(*colors)` はチャンネルごとに平均して中間色を返します（**アルファは無視**。結果の不透明度は1.0）。
- `random_color()` はManimパレット全体からランダムに1色選びます。
- `random_bright_color()` は `WHITE` と半々にブレンドしたランダム色です（**高コスト** — ループ内で大量に呼ばないでください）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `color1` / `color2` | `ManimColor` | 必須 | 補間の両端。パース可能な任意の色が使えます |
| `alpha` | `float` | 必須 | `0` = color1、`1` = color2 |
| `*colors` | `ParsableManimColor` | 必須 | 平均する色（1つ以上） |

> **戻り値**：`ManimColor`。

#### サンプル：色選択関数と3つのインスタンスメソッドをまとめて

3つの行があり、それぞれが1つのグループを示します：

- 1行目は3つの色選択関数（平均／ランダム／明るいランダム。ランダム部分は `random.seed(7)` で固定）。
- 2行目は `invert()` / `opacity(0.35)`。
- 3行目は、暗いパネルと明るいパネルで `contrasting()` が自動的に選ぶ文字色です。

```python
import random

from real_time_manim import Scene, Square, Rectangle, Text, VGroup, ManimColor, \
    average_color, random_color, random_bright_color, RED, BLUE, YELLOW, \
    WHITE, GREY_B, UP, DOWN, LEFT, RIGHT, FadeIn, Write
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorHelpersDemo(Scene):
    def construct(self):
        win = MLWindow(960, 540)   #create an RTM window
        win.scene = self   #bind the manim window named "self" to the RTM window named "win"
        title = Text("01b-ColorHelpers", font_size=34, color=YELLOW).to_edge(UP)   #page title
        win.play(Write(title), run_time=0.5)   #write out the title

        random.seed(7)   #pin the random seed so every run (on either engine) draws the same colors
        # —— row 1: three color-picking functions ——
        gen = [average_color(RED, BLUE), random_color(), random_bright_color()]   #average / random / bright random
        glab = ["average_color(RED, BLUE)", "random_color()", "random_bright_color()"]
        gsw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in gen])
        gsw.arrange(RIGHT, buff=1.2).move_to(UP * 1.7)   #three blocks in a row, spaced for the labels
        gt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(glab, gsw)])   #function name below each block
        gh = VGroup(*[Text(c.to_hex(), font_size=15, color=WHITE).next_to(m, UP, buff=0.18)
                      for c, m in zip(gen, gsw)])   #hex result above each block
        # —— row 2: three instance methods ——
        src = ManimColor("RED")
        meth = [src, src.invert(), src.opacity(0.35)]   #original / per-channel inversion / alpha-only swap
        mlab = ["'RED'", "invert()", "opacity(0.35)"]
        msw = VGroup(*[Square(side_length=1.3, stroke_width=2).set_fill(c, 1) for c in meth])
        msw.arrange(RIGHT, buff=1.2).move_to(DOWN * 0.35)   #three blocks in a row
        mt = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, DOWN, buff=0.18)
                      for s, m in zip(mlab, msw)])   #method name below each block
        # —— row 3: contrasting picks a readable text color ——
        dark = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#333333", 1)
        dark.set_stroke(GREY_B, 1).move_to(LEFT * 2.1 + DOWN * 2.5)   #dark backing panel
        dtx = Text("dark bg -> white text", font_size=20,
                   color=ManimColor("#333333").contrasting()).move_to(dark)   #picks white text on the dark panel
        lite = Rectangle(width=3.6, height=1.0, stroke_width=2).set_fill("#DDDDDD", 1)
        lite.set_stroke(GREY_B, 1).move_to(RIGHT * 2.1 + DOWN * 2.5)   #light backing panel
        ltx = Text("light bg -> black text", font_size=20,
                   color=ManimColor("#DDDDDD").contrasting()).move_to(lite)   #picks black text on the light panel
        self.add(gt, gh, mt)   #labels go in first
        win.play(FadeIn(gsw), FadeIn(gt), FadeIn(gh), run_time=0.6)   #row 1 blocks and labels
        win.play(FadeIn(msw), FadeIn(mt), run_time=0.6)   #row 2 blocks and labels
        win.play(FadeIn(VGroup(dark, dtx, lite, ltx)), run_time=0.6)   #row 3 contrast panels
        win.play(Wait(0.6))   #wait 0.6s
        win.close()   #close the RTM window
```

このコードの動作：3つの行があり、それぞれが1つのグループを示します。

- 1行目の3つのブロックは「赤と青の平均」（ピンクがかった紫）、`random_color()` が引いた色、そして `random_bright_color()` が白と半々にブレンドして作った淡い色です。各ブロックの上には `to_hex()` の結果が表示されます。
- 2行目は純粋な赤から始まります：`invert()` はシアンがかった青の補色を、`opacity(0.35)` は半透明の赤（黒背景では暗い赤）を返します。
- 3行目の2つのパネルは暗色と明色で、`contrasting()` がそれぞれに白文字と黒文字を選びます — 「暗い背景には白文字、明るい背景には黒文字」を1行で解決します。

<video src="../../en_US/08-Utilities/assets/RTM output/01b-Colors-Advanced-helpers.mp4" controls width="560"></video>

> 注意：
>
> - `random_color()` / `random_bright_color()` はPythonのグローバル乱数状態を使用するため、**実行ごとに色が変わります** — サンプル冒頭の `random.seed(7)` は、両エンジンと毎回のレンダリングが同じ色を描画するためのものです。実際のプロジェクトでは、自分でシードを制御することを忘れないでください。
> - `random_bright_color()` は公式に「高コスト」とマークされています — 大きなループの中に入れないでください。

### その他のカラーモジュールツール

| シグネチャ | 意味 |
| --- | --- |
| `color_to_rgb(color) -> FloatRGB` | パース可能な任意の色 → 0〜1のfloat3つ |
| `color_to_rgba(color, alpha=1.0) -> FloatRGBA` | → 0〜1のfloat4つ |
| `color_to_int_rgb(color) -> IntRGB` | → 0〜255のint3つ |
| `color_to_int_rgba(color, alpha=1.0) -> IntRGBA` | → 0〜255のint4つ |
| `rgb_to_color(rgb) -> ManimColor` | 3要素配列 → 色 |
| `rgba_to_color(rgba) -> ManimColor` | 4要素配列 → 色 |
| `rgb_to_hex(rgb) -> str` | 3要素配列 → `"#RRGGBB"` |
| `hex_to_rgb(hex_code) -> FloatRGB` | `"#RRGGBB"` → float3つ |
| `invert_color(color) -> ManimColor` | `color.invert()` の関数形式 |
| `get_shaded_rgb(rgb, point, unit_normal_vect, light_source) -> FloatRGB` | 曲面の向きと光源によるシェーディング（カスタム3Dシェーディング） |
| `HSV` | `HSV([h, s, v], alpha=1.0)`。読み書き可能な属性 `hue/saturation/value`（エイリアス `h/s/v`）。`RGBA` は `ManimColor` のエイリアス |
| `RandomColorGenerator(seed=None, sample_colors=None)` + `.next() -> ManimColor` | シード可能な色生成器。`sample_colors` で候補パレットを制限 |

未掲載：`to_rgb` / `to_int_rgb` / `to_rgba` / `to_int_rgba` / `to_rgba_with_alpha` / `to_integer` / `to_hsv` / `to_hsl` / `into` — すべて値の読み取り／表現変更で数値を返すだけであり、視覚的な出力はありません。

`ManimColor.gradient` — 常に `NotImplementedError` を発生させます。代わりに `color_gradient` を使用してください。

`color_to_*` / `rgb_to_*` / `hex_to_rgb` / `invert_color` / `get_shaded_rgb` / `HSV` / `RGBA` / `RandomColorGenerator` — サンプルで既に示されている対応メソッドとビット単位で同等です（`RandomColorGenerator(seed=...)` は制御可能な `random_color()` にすぎません）。そのため、個別のクリップには新しい情報はありません。

---

関連：[Colors](01-Colors.md) | [Rate Functions](02-Rate-Functions.md)