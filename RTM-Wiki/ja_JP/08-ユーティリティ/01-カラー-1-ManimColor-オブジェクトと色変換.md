# カラー (1): ManimColor オブジェクトと色変換

`ManimColor` は Manim の統一されたカラーオブジェクトです。ほぼすべての `color=` / `fill_color=` 引数がこれを受け取ります。色の指定方法はかなり寛容で、色名文字列、16進数、整数、タプルなどがすべて機能します。

これは `utils/color/core.py` に存在し、すべては `from manim import ...` で利用できます。手書きの色については、定義済み定数（`RED`、`BLUE_C` など）を優先し、直接操作するのは計算、グラデーション、プログラムによる生成が必要な場合のみにしてください。

このページの3つのサンプルはすべて RTM でレンダリングされています（RTM には専用のカラーモジュールがなく、色は一般的なレンダリングを通じてベクタージオメトリに付随します）。

## 引数

### `ManimColor(value, alpha)`

```python
ManimColor(value: ParsableManimColor | None, alpha: float = 1.0)
```

内部的には4つの0〜1の浮動小数点数 `[r, g, b, a]` です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `value` | `ParsableManimColor \| None` | 必須 （`None` = 純黒） | 以下で渡すことができるものは表の通りです：`ManimColor` 自身、定義済み色名文字列、16進文字列、int、int/float のタプルなど… |
| `alpha` | `float` | `1.0` | 不透明度 0-1。`value` がすでに8桁の16進数または4タプルを含む場合、アルファが含まれます。**再度 `alpha` を渡すと上書きされます** |

> **戻り値**: `ManimColor` インスタンス。

**サポートされる `value` の形式（`ParsableManimColor`）**:

| 形式 | 例 | 説明 |
| --- | --- | --- |
| `ManimColor` | `ManimColor(RED)` | 内部の値を直接再利用します。 |
| 定義済み色名文字列 | `"RED"`, `"blue_e"` | 大文字小文字を区別しません。不明な名前は `ValueError` を発生させます。 |
| 16進文字列 | `"#FF8800"`, `"0xFF8800"`, `"#F80"`, `"#FF880080"` | 3/4桁の形式は自動的に拡張されます。8桁のうち最後の2つはアルファです。 |
| int | `0xFF8800`, `16744448` | `0xRRGGBB` として解釈されます。 |
| int タプル/配列 | `(255, 0, 0)`, `np.array([255,0,0])` | 0〜255 として解釈されます。 |
| float タプル/配列 | `(1.0, 0.0, 0.0)`, `(1.0, 0.0, 0.0, 0.5)` | 0〜1 として解釈されます。4タプルにはアルファが含まれます。 |
| `get_hex()` を持つオブジェクト | — | それを呼び出し、16進数として解析します。 |

**構築用の静的メソッド/クラスメソッド**:

| シグネチャ | 意味 |
| --- | --- |
| `ManimColor.parse(color, alpha=1.0) -> ManimColor \| list[ManimColor]` | 1つの色 → 1つの `ManimColor`。シーケンス → `list`（**タプルはシーケンスとして扱われ**、要素ごとに解析されます） |
| `ManimColor.from_rgb(rgb, alpha=1.0)` | 3要素の RGB（int か float を自動検出）から構築します |
| `ManimColor.from_rgba(rgba)` | 4要素の RGBA から構築します |
| `ManimColor.from_hex(hex_str, alpha=1.0)` | `"#XXXXXX"` から構築します |
| `ManimColor.from_hsv(hsv, alpha=1.0)` | `[h, s, v]`（それぞれ0〜1）から構築します。RTM で検証済み：**タプルを渡してください** — `list` は int の RGB 配列として誤解析され、誤った色になります。 |
| `ManimColor.from_hsl(hsl, alpha=1.0)` | `[h, l, s]`（それぞれ0〜1）から構築します |

#### サンプル: 5つの `value` の形式と `to_hex`

5つのブロックが一列に並び、それぞれ異なる `value` の形式で構築されています。各ブロックの上にはソースの形式、下には `to_hex()` の出力が表示されます。最後のブロックは `alpha` 引数による半透明効果も示しています。

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorParseDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-ManimColor", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        vals = [ManimColor("#FF8800"), ManimColor((255, 0, 0)), ManimColor(0x00FF00),   # 16進文字列 / 0〜255 int タプル / int
                ManimColor("RED"), ManimColor("BLUE", alpha=0.4)]   # 定義済み色名 / 色名 + "alpha" 引数
        labs = ["'#FF8800'", "(255, 0, 0)", "0x00FF00", "'RED'", "alpha=0.4"]   # 各色のソースでの記述方法
        sw = VGroup(*[Square(side_length=1.0, stroke_width=2).set_fill(c, 1) for c in vals])   # 5つのカラーブロック、不透明度0.9で塗りつぶし
        sw.arrange(RIGHT, buff=0.5).move_to(UP * 0.55)   # 左から右へ一列に配置
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.18)
                       for s, m in zip(labs, sw)])   # 各ブロックの上：value の記述方法
        hx = VGroup(*[Text(c.to_hex(), font_size=16, color=WHITE).next_to(m, DOWN, buff=0.18)
                      for c, m in zip(vals, sw)])   # 各ブロックの下：to_hex() の結果
        hint = Text("to_hex() -> '#RRGGBB'", font_size=22, color=YELLOW).to_edge(DOWN)   # 下の行が to_hex から来ていることを示す
        self.add(sw, src, hx, hint)   # ブロック、両方のラベル行、ヒントをシーンに追加
        win.play(FadeIn(sw), run_time=1.2)   # ブロックの行全体がフェードイン
        win.play(FadeIn(src), FadeIn(hx), run_time=1.2)   # ソース形式と16進結果の行がフェードイン
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 5つのブロックは、16進文字列、`0-255` int タプル、int、色名文字列、色名 + `alpha=0.4` から構築され、一列に配置されています。

上の行は各ブロックのソースでの記述方法、下の行は `to_hex()` によって返される `#RRGGBB` です。同じ色の2つの表現が並んでいます。

最後のブロックは `alpha=0.4` のため黒背景で明らかに暗くなっています。不透明度が効果を発揮した証拠です。

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-parse.mp4" controls width="560"></video>

> 注意:
>
> - `alpha` 引数は `value` 内のアルファと衝突します。`ManimColor("#FF880080")` では `80` がすでにアルファなので、`alpha=0.9` と書くと上書きされます。
> - 色名は大文字小文字を区別しません（`"RED"`、`"blue_e"` の両方が機能します）。間違った名前は直接 `ValueError` を発生させます。

### `ManimColor.to_hex(with_alpha)`

```python
ManimColor.to_hex(with_alpha: bool = False) -> str
```

大文字の `"#RRGGBB"` を出力します。印刷や設定ファイルの書き出し、ロギングで最も一般的な変換です。**戻り値** は `str`。その視覚的効果は前のサンプルに組み込まれています — 各ブロックの下の行がその出力です。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `with_alpha` | `bool` | `False` | `False` は6桁の `#RRGGBB` を出力し、`True` は8桁の `#RRGGBBAA` を出力します。 |

### `ManimColor.darker` / `ManimColor.lighter`

```python
ManimColor.darker(blend: float = 0.2) -> Self
ManimColor.lighter(blend: float = 0.2) -> Self
```

`darker` はより深い色にするために `BLACK` に向かって補間し、`lighter` はより明るい色にするために `WHITE` に向かって補間します（完全に対称な使い方）。**新しいオブジェクトを返し、元のオブジェクトは変更しません**。不透明度は保持されます。1つの色相内で濃淡を作る最も簡単な方法です（ヘッダー/セル/影など）。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `blend` | `float` | `0.2` | `darker`: 0 = 変更なし、1 = 純黒。`lighter`: 0 = 変更なし、1 = 純白。0〜1 の任意の float が有効です。 |

> **戻り値**: 新しい `ManimColor`（元のオブジェクトは変更されません）。

#### サンプル: 1つの色相内での濃淡

`RED` を起点に、2段階明るく、2段階暗くし、元の色を中央に置きます。白方向/黒方向へのグラデーションが一目でわかります。

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorDepthDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-darker-lighter", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        base = ManimColor("RED")   # 基本色: 定義済み名 "RED"
        cols = [base.lighter(0.6), base.lighter(0.3), base,   # 白方向へ2段階 + 元の色
                base.darker(0.3), base.darker(0.6)]   # 黒方向へ2段階
        labs = ["lighter(0.6)", "lighter(0.3)", "'RED'", "darker(0.3)", "darker(0.6)"]   # 各ブロックの由来
        sw = VGroup(*[Square(side_length=1.1, stroke_width=2).set_fill(c, 1) for c in cols])   # 5つのカラーブロック
        sw.arrange(RIGHT, buff=0.45).move_to(UP * 0.55)   # 左から右へ一列に配置
        src = VGroup(*[Text(s, font_size=15, color=GREY_B).next_to(m, UP, buff=0.2)
                       for s, m in zip(labs, sw)])   # 各ブロックの上に blend 呼び出しをラベル付け
        note = Text("new object, original unchanged", font_size=20, color=YELLOW).to_edge(DOWN)   # 「新しいオブジェクトを返す」ことを強調
        self.add(sw, src, note)   # ブロック、ラベル、ノートをシーンに追加
        win.play(FadeIn(sw), run_time=1.2)   # ブロックの行全体がフェードイン
        win.play(FadeIn(src), FadeIn(note), run_time=1.2)   # ラベルとノートがフェードイン
        win.play(Wait(1.6))   # 1.6秒待機
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: `ManimColor("RED")` を基本として、左の2つのブロックは `lighter(0.6)` / `lighter(0.3)`（さらに左は淡いピンクに近い）、中央は元の色そのもの、右の2つのブロックは `darker(0.3)` / `darker(0.6)`（さらに右は暗い赤に近い）です。中央のブロックは純粋な赤のままで、これらのメソッドが**新しいオブジェクトを返し**、`base` 自身を決して変更しないことを示しています。

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-depth.mp4" controls width="560"></video>

> 注意:
>
> - `blend` が1を超えたり0未満でもエラーにはなりませんが、0/1 の端点の効果にクランプされます。
> - `darker` / `lighter` は色のみを変更し、不透明度は変更しません。アルファを持つ色でも濃淡は変わりますが、不透明度はそのまま保持されます。

### `color_gradient(reference_colors, length_of_output)`

```python
color_gradient(reference_colors: Iterable[ParsableManimColor], length_of_output: int) -> list[ManimColor]
```

参照色のリストを `length_of_output` 個の色に均等に展開します（隣接するストップ間の線形補間）。ヒートバー、カラースケール、`VGroup` を1つずつ着色するのに使用します。**戻り値** は `list[ManimColor]`。

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `reference_colors` | `Iterable[ParsableManimColor]` | 必須 | 参照色（1つ以上。1つだけの場合は出力いっぱいに複製されます）。解析可能な色なら何でも機能します。 |
| `length_of_output` | `int` | 必須 | 出力色の数（`0` は空リストを返します）。非負の int なら何でも機能します。 |

#### サンプル: 同じ参照色、2つの `length_of_output`

3つの参照色 `RED → YELLOW → BLUE` を、6色と14色の2つのランプに展開します。異なるのは数だけです。

```python
from real_time_manim import (
    Scene, Square, Text, VGroup,
    ManimColor, color_gradient,
    RED, YELLOW, BLUE, WHITE, GREY_B,
    UP, DOWN, RIGHT, FadeIn, Write,
)
from real_time_manim.vulkan_bind import MLWindow, Wait

class ColorGradientDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim ウィンドウを "win" という名前の RTM ウィンドウにバインド
        title = Text("01-color_gradient", font_size=34, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書き出す

        ramp6 = color_gradient([RED, YELLOW, BLUE], 6)   # 3つの参照色を6つに展開
        sq6 = VGroup(*[Square(side_length=0.7, stroke_width=1).set_fill(c, 1) for c in ramp6])   # 6つの大きなカラーブロック
        sq6.arrange(RIGHT, buff=0.08).move_to(UP * 1.0)   # 太いランプに配置
        lab6 = Text("color_gradient([RED, YELLOW, BLUE], 6)", font_size=17, color=GREY_B)
        lab6.next_to(sq6, UP, buff=0.25)   # 太いランプの上に呼び出しをラベル付け

        ramp14 = color_gradient([RED, YELLOW, BLUE], 14)   # 同じ参照色を14個に展開
        sq14 = VGroup(*[Square(side_length=0.45, stroke_width=1).set_fill(c, 1) for c in ramp14])   # 14個の小さなカラーブロック
        sq14.arrange(RIGHT, buff=0.05).move_to(DOWN * 0.7)   # 細いランプに配置
        lab14 = Text("color_gradient([RED, YELLOW, BLUE], 14)", font_size=17, color=GREY_B)
        lab14.next_to(sq14, UP, buff=0.22)   # 細いランプの上に呼び出しをラベル付け
        note = Text("same reference colors, different length_of_output", font_size=19,
                    color=YELLOW).to_edge(DOWN)   # 2つの行は数だけが異なる
        win.play(FadeIn(sq6), FadeIn(lab6), run_time=1.2)   #coarse bar first
        win.play(FadeIn(sq14), FadeIn(lab14), FadeIn(note), run_time=1.2)   #fine bar and note next
        win.play(Wait(1.6))   #wait 1.6s
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作: 同じ参照色 `[RED, YELLOW, BLUE]` が `color_gradient` を2回通過します。上に6セルの行、下に14セルの行があり、どちらも赤から黄色を経て青へ変化します。参照色は変更されず、変化するのは `length_of_output` だけなので、変わるのはサンプリング密度のみです。セルが多いほど色のステップが細かくなります。ヒートバーでは、望む滑らかさに応じて大きな数を選んでください。

<video src="../../en_US/08-Utilities/assets/RTM output/01-Colors-gradient.mp4" controls width="560"></video>

> 注意: `color_gradient` は**モジュールレベルの関数**です（`from manim import color_gradient`）。同名のメソッド `ManimColor.gradient(...)` は直接 `NotImplementedError` を発生させます。混同しないでください。

実演されていないもの: `ManimColor.parse` / `from_rgb` / `from_rgba` / `from_hex` / `from_hsv` / `from_hsl` — これら6つはすべて構築のショートカットで、その色は直接 `ManimColor(...)` を呼び出すのとビット単位で同一です（サンプル1で最終結果をすでにカバーしています）。したがって、別のクリップには追加情報がありません。

`to_hex(with_alpha=True)` はアルファの2桁を追加するだけで、同様に単独の視覚的効果はありません。`alpha` と8桁の16進数のどちらが優先されるかは数値でしか見えませんが、サンプル1の半透明ブロックがすでに視覚的な結論を示しています。

---

関連: [カラー応用](01b-色-2-補間とモジュールレベルのツール.md) | [レート関数](02-レート関数.md)
