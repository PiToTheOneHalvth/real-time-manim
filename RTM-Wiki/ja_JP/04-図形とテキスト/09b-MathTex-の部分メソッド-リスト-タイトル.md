# MathTex の部分メソッド、リスト、タイトル

[LaTeX](09-LaTeX.md) に続いて：数式の部分に対する色付け / 取得 / 不透明度メソッド、および LaTeX の箇条書きリストとページヘッダーのタイトル。各メソッドにつき 1 つのサンプルで、そのメソッドの**入力可能なすべてのパラメータ**を 1 回ずつ変更します。

> **部分の分割方法**：`{{ }}` マーカーは**単一の文字列引数内でのみ**効果があります。`MathTex("{{x}}^2+{{y}}^2={{z}}^2")` は実際には `x` と `^2+{{y}}^2={{z}}^2` の 2 つの部分に分割されます（テストでは両エンジンで一貫）。部分ごとに色付けや取得を行うには、各部分を**別々の引数**として書きます：`MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2")`。以下のすべてのサンプルでは後者の形式を使用します。

## パラメータ

### `MathTex.set_color_by_tex`

```python
def set_color_by_tex(self, tex: str, color: ParsableManimColor, **kwargs) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `tex` | `str` | 必須 | 部分のテキスト（その部分の `tex_string` と**完全に一致**する必要があります。例：`"x"`）。サンプルでは `x`/`y`/`z` を順番に色付けします |
| `color` | `ManimColor` | 必須 | 対象の色。異なる数式で同じ部分を異なる色にすることができます（サンプルの最後の数式では `x→ORANGE`、`z→PURPLE` を 2 回連鎖させています） |

#### サンプル：x / y / z を順番に色付け + 2 回連鎖

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("09b-set_color_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— 同じ数式、3 つのそれぞれを 1 回ずつ色付け（毎回 1 つの "tex / color" ペア）——
        pairs = [("x", RED), ("y", GREEN), ("z", BLUE)]   # "tex / color" パラメータ
        for i, (tex, col) in enumerate(pairs):
            eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
            eq.set_color_by_tex(tex, col)   # "tex = 部分テキスト / color = 対象色" パラメータ
            eq.move_to([-4.2 + i * 4.2, 0.9, 0])
            cap = Text('set_color_by_tex("%s")' % tex, font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
            win.play(Write(eq), FadeIn(cap), run_time=1.2)   # x を赤、y を緑、z を青に順番に色付け

        # —— 一部は異なる数式で異なる色にできる ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=52)
        eq2.set_color_by_tex("x", ORANGE)   # 同じ "x"、今回はオレンジ
        eq2.set_color_by_tex("z", PURPLE)   # もう一度、パープル
        eq2.move_to([-1.6, -1.7, 0])
        cap2 = Text('x->ORANGE  z->PURPLE', font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # 2 回連鎖
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 2: set_color_by_tex_to_color_map —— 一度に多くの部分を色付け
```

このコードの動作：同じ一連の数式が 3 回描画され、それぞれ 1 つの部分のみを色付けします（赤の `x`、緑の `y`、青の `z`）。その際に使用した `tex` をキャプションに表示します。最後の数式では**同じオブジェクト**に対して `set_color_by_tex` を続けて 2 回呼び出し、`x` をオレンジ、`z` をパープルにし、`y` は白のままです。つまり、その場で再色付けされ、連鎖可能です。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colorbytex.mp4" controls width="560"></video>

> 注意: `tex` は部分の `tex_string` と**完全に一致**する必要があります（部分文字列一致や空白の差異の許容はありません）。色付けは色のみを変更し、ジオメトリは変更しないため、`get_part_by_tex` の検索には影響しません。

### `MathTex.set_color_by_tex_to_color_map`

```python
def set_color_by_tex_to_color_map(self, texs_to_color_map: dict[str, ParsableManimColor], **kwargs) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `texs_to_color_map` | `dict[str, color]` | 必須 | 部分 → 色の辞書。一度に多くの部分を色付けします。`set_color_by_tex` を繰り返し呼び出すのと同等です。構築時の引数 `MathTex(..., tex_to_color_map={...})` としても指定できます（サンプルでは両方を示します） |

#### サンプル：メソッド形式 + 構築引数形式

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class ColorMapDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("09b-set_color_by_tex_to_color_map", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— メソッド形式：一度に 1 つの辞書を渡す ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_color_by_tex_to_color_map({"x": RED, "y": GREEN, "z": BLUE})   # "texs_to_color_map" パラメータ
        eq.move_to([0, 0.9, 0])
        cap = Text("set_color_by_tex_to_color_map({...})", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)   # 3 つの部分を一度に色付け

        # —— 構築引数形式：完全に同等、MathTex(...) に書くだけ ——
        eq2 = MathTex("{{a}}^2", "+", "{{b}}^2", "=", "{{c}}^2", font_size=72,
                      tex_to_color_map={"a": ORANGE, "b": TEAL, "c": PURPLE})   # "tex_to_color_map" パラメータ
        eq2.move_to([0, -1.7, 0])
        cap2 = Text("MathTex(..., tex_to_color_map={...})", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.35)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)   # 構築時点で色付けされる
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 3: get_part_by_tex —— 一部を取得 =====================
```

このコードの動作：上の数式ではメソッド形式で `{"x": RED, "y": GREEN, "z": BLUE}` を渡し、3 つの部分を一度に色付けします。下の数式では同じ辞書を構築引数 `tex_to_color_map=` に書き込み、全く同じ効果になります。唯一の違いは、オブジェクトの構築時に与えるか後から与えるかです。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-colormap.mp4" controls width="560"></video>

> 注意: 辞書に指定された名前の部分が数式内に存在しない場合、**黙って無視**されます（エラーなし）。そのためキーのタイプミスがあってもクラッシュしませんが、何も色付けされません。後でフレームを一目確認するのが最も安全です。

### `MathTex.get_part_by_tex`

```python
def get_part_by_tex(self, tex: str, **kwargs) -> Mobject:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `tex` | `str` | 必須 | 部分のテキスト。**一致するものがない場合は `None` を返します**（エラーにはなりません。次のように `part.width` を使用した場合にのみ `AttributeError` が発生します。テストでは両エンジンで一貫） |

一致する部分のサブオブジェクトを返します。

#### サンプル：一部分を取得してボックス化 / 単独で移動

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class GetPartDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("09b-get_part_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— 取得したサブオブジェクトは単独でアニメーション可能（ここではボックス化）——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72).move_to([0, 0.9, 0])
        part = eq.get_part_by_tex("y")   # "tex = 部分テキスト" パラメータ
        box = Rectangle(width=part.width + 0.3, height=part.height + 0.3,
                        color=YELLOW).move_to(part.get_center())   # "y" だけをボックス化
        win.play(Write(eq), run_time=1.2)   # 最初に数式を書く
        win.play(Create(box), run_time=1.0)   # 取得した部分をボックス化

        # —— 取得した部分は単独で移動も可能 ——
        eq2 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72).move_to([0, -1.7, 0])
        part2 = eq2.get_part_by_tex("b")
        win.play(Write(eq2), run_time=1.2)
        win.play(part2.animate.shift(UP * 1.2), run_time=1.2)   # "b" を単独で持ち上げる
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 4: set_opacity_by_tex —— 1 つを強調し、残りを暗くする =========
```

このコードの動作：最初の数式では `y` 部分を取得し、その幅と高さから黄色のボックスを作成して正確に合わせます。2 番目の数式では `b` 部分を取得し、`.animate.shift(UP * 1.2)` を使って**単独で**持ち上げます。どちらも、取得したものが測定やアニメーションを個別に行える実際のサブオブジェクトであることを示しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-getpart.mp4" controls width="560"></video>

> 注意: 返されるのは**シーン内のサブオブジェクトそのもの**（コピーではない）なので、それを変換すると画面上の数式が直接変更されます。一致するものがない場合は `None` が返るため、使用する前に null チェックを行ってください。

### `MathTex.set_opacity_by_tex`

```python
def set_opacity_by_tex(self, tex: str, opacity: float = 0.5, remaining_opacity: float | None = None, **kwargs) -> Self:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `tex` | `str` | 必須 | 不透明度を設定する部分 |
| `opacity` | `float` | `0.5` | その部分の不透明度。サンプルでは最初にデフォルトの 0.5 を使用し、その後明示的に `1.0` を指定します |
| `remaining_opacity` | `float \| None` | `None` | 残りの部分の不透明度。省略すると「この部分のみ変更」、指定すると「1 つを強調し残りを暗くする」ことになります（サンプルでは `0.25` / `0.3` を使用） |

#### サンプル：デフォルト / 明示的な強調 / フォーカスの変更

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class OpacityByTexDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("09b-set_opacity_by_tex", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— 不透明度はデフォルトで 0.5。remaining_opacity を指定しないと他は変わらない ——
        eq = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq.set_opacity_by_tex("y")   # "tex" パラメータのみ：デフォルトで opacity=0.5
        eq.move_to([-2.2, 0.9, 0])
        cap = Text("set_opacity_by_tex('y')", font_size=18, color=GREY_B).next_to(eq, DOWN, buff=0.4)
        win.play(Write(eq), FadeIn(cap), run_time=1.2)

        # —— opacity を明示 + remaining_opacity：フォーカスを明るく、残りを暗く ——
        eq2 = MathTex("{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=72)
        eq2.set_opacity_by_tex("y", opacity=1.0, remaining_opacity=0.25)   # "opacity / remaining_opacity" パラメータ
        eq2.move_to([2.2, 0.9, 0])
        cap2 = Text("opacity=1.0 remaining=0.25", font_size=18, color=GREY_B).next_to(eq2, DOWN, buff=0.4)
        win.play(Write(eq2), FadeIn(cap2), run_time=1.2)

        # —— 同じ数式に対して 2 回呼び出し：異なる部分を順番に強調 ——
        eq3 = MathTex("{{a}}", "+", "{{b}}", "=", "{{c}}", font_size=72)
        eq3.set_opacity_by_tex("b", opacity=1.0, remaining_opacity=0.3)
        eq3.move_to([0, -1.7, 0])
        cap3 = Text("highlight 'b'", font_size=18, color=GREY_B).next_to(eq3, DOWN, buff=0.35)
        win.play(Write(eq3), FadeIn(cap3), run_time=1.2)
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 5: MathTexPart —— 部分を反復処理して tex_string を読む =====
```

このコードの動作：

- 左側のものは `tex="y"` のみを指定するため、`y` はデフォルトの 0.5 にフェードし、残りはそのままです。
- 右側のものは `opacity=1.0` と `remaining_opacity=0.25` の両方を指定するため、`y` が最も明るく、他はすべて暗くなります（「フォーカスの強調」）。
- 下のものは異なる数式で同じ使い方を繰り返しています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-opacitybytex.mp4" controls width="560"></video>

> 注意: `remaining_opacity` と `opacity` は**独立した 2 つの値**です。前者を省略すると他の部分はそのままです。指定するとそれらが変化します。連続して呼び出すと、前回その部分に設定した値を上書きします。

### `MathTexPart`

```python
# 直接構築されない：MathTex が分割した後の単一の部分を表す内部クラス
```

| メンバー | 型 | 説明 |
| --- | --- | --- |
| `.tex_string` | `str` | その部分の LaTeX テキスト。マッチングや表示に使用できます |
| (直接構築されない) | — | インスタンスは `MathTex` 内部で生成されます。`MathTex.submobjects` や `.family_members_with_points()` を反復処理する際に遭遇します |

#### サンプル：部分を反復処理し、それぞれの `tex_string` をリスト表示

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class PartsDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("09b-MathTexPart", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— サブオブジェクトの反復処理：各 MathTexPart は独自の .tex_string を持つ ——
        eq = MathTex(r"{{x}}^2", "+", "{{y}}^2", "=", "{{z}}^2", font_size=64)
        eq.move_to([0, 1.4, 0])
        win.play(Write(eq), run_time=1.5)   # 最初に数式を書く

        labels = VGroup()   # 各部分の tex_string を下に順番に表示
        for i, part in enumerate(eq.submobjects):
            txt = getattr(part, "tex_string", "(no tex_string)")   # "tex_string" 属性
            labels.add(Text("%d: %s" % (i, txt), font_size=18, color=GREY_B))
        labels.arrange(DOWN, buff=0.08).next_to(eq, DOWN, buff=0.35)
        win.play(FadeIn(labels), run_time=1.2)   # 部分テキストを 1 つずつリスト表示
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 6: BulletedList —— 箇条書きリスト =========================
```

このコードの動作：数式の `submobjects` を 1 つずつ反復処理し、各 `MathTexPart` の `tex_string` を読み取り、下にラベルリストとして配置します。画面上では `0: x`、`1: ^2`、`2: +` のようなペアが見えます。これが上記のメソッドが部分をマッチングするために使用するテキストです。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-parts.mp4" controls width="560"></video>

> 注意: **`submobjects` の順序は LaTeX の記述順**です（`^2` や `+` などの非文字部分も含む）。インデックスベースの検索を行う場合はその順序で数えてください。

### `BulletedList`

```python
def __init__(self, *items: str, buff: float = MED_LARGE_BUFF, dot_scale_factor: float = 2, tex_environment: str | None = None, dot_buff: float = SMALL_BUFF, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*items` | `str...` | 必須 | 各項目につき 1 つの文字列。サンプルでは 3 / 3 項目を使用 |
| `buff` | `float` | `MED_LARGE_BUFF` (0.5) | 項目間隔。サンプルでは比較のため `0.6 ×` に狭めています |
| `dot_scale_factor` | `float` | `2` | 箇条書きドットの拡大率。サンプルでは 4 に拡大しています |
| `tex_environment` | `str \| None` | `None` | **変更しないでください**：外側の LaTeX 環境。通常はデフォルトのままにします（変更するとリスト全体の組版環境が変わります） |
| `fade_all_but(index_or_string, opacity=0.5)` | method | — | メソッド。**インデックスのみ**サポートされます。文字列を渡すと `Exception: Could not locate part by provided tex string '…'` が発生します（`BulletedList` 項目の `tex_string` には末尾に `\\` 改行が含まれるため、プレーンテキストも `\item x` も一致しません。**両エンジンで一貫**）。サンプルではインデックスのみ使用します |

#### サンプル：デフォルト間隔 / 狭い間隔 + 拡大ドット / `fade_all_but` によるフォーカス変更

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class BulletedListDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド
        title = Text("09b-BulletedList", font_size=30, color=YELLOW).to_edge(UP)   # ページタイトル
        win.play(Write(title), run_time=1.0)   # タイトルを書く

        # —— buff はデフォルト、dot_scale_factor はデフォルトの 2 ——
        bl = BulletedList("first item", "second item", "third item",
                          font_size=40)   # "*items" パラメータ
        bl.move_to([-3.2, 0.9, 0])
        win.play(Write(bl), run_time=1.3)   # デフォルトの間隔とドットサイズ

        # —— buff を狭く + dot_scale_factor を拡大 ——
        bl2 = BulletedList("tight", "spacing", "list", font_size=40,
                           buff=MED_LARGE_BUFF * 0.6,   # "buff" パラメータ：項目間隔
                           dot_scale_factor=3,
                           dot_buff=SMALL_BUFF * 2.0)   # "dot_scale_factor" パラメータ：ドットの拡大
        bl2.move_to([2.6, 0.9, 0])
        cap2 = Text("buff=0.6x  dot_scale_factor=3", font_size=18, color=GREY_B).next_to(bl2, DOWN, buff=0.4)
        win.play(Write(bl2), FadeIn(cap2), run_time=1.3)

        # —— fade_all_but：1 つを除く全項目を "index" で暗くする ——
        bl3 = BulletedList("alpha", "beta", "gamma", font_size=40).move_to([-1.6, -1.3, 0])
        win.play(Write(bl3), run_time=1.2)
        cap3 = Text("fade_all_but(1, opacity=0.25)", font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45)
        bl3.fade_all_but(1, opacity=0.25)   # "index_or_string=1" パラメータ：項目 1 のみそのまま
        win.play(FadeIn(cap3), run_time=0.9)
        bl3.fade_all_but(2, opacity=0.25)   # パラメータを 2 に切り替え：項目 0 と 1 を暗くする
        cap3.become(Text("fade_all_but(2, opacity=0.25)",
                         font_size=18, color=GREY_B).next_to(bl3, DOWN, buff=0.45))
        win.play(Wait(0.9))
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる


# ===== サンプル 7: Title —— ページヘッダータイトルとその下線 ==========
```

このコードの動作：

- 左側はデフォルトパラメータのリストです。
- 右側は `buff` が 0.6× に狭められ、`dot_scale_factor` が 4 に拡大されているため、項目がより密集しドットが大きくなっています。
- 下のものは `fade_all_but` の 2 つのインデックスを示しています。最初に `1`（`beta` のみ明るい）、次に `2`（`alpha` と `beta` が暗くなり、`gamma` のみ残る）。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-bulletedlist.mp4" controls width="560"></video>

> 注意: `fade_all_but` は**暗くする**項目のみを与えられた `opacity` に変更します。以前に暗くされ、この呼び出しの「残り」に含まれない項目は**自動的には復元されません**（サンプルの 2 回目の呼び出し後も `beta` は暗いままです）。1 つずつ復元するには、各項目に対して自分で `set_opacity` を呼び出してください。

### `Title`

```python
def __init__(self, *text_parts: str, include_underline: bool = True, match_underline_width_to_text: bool = False, underline_buff: float = MED_SMALL_BUFF, **kwargs) -> None:
```

| 引数 | 型 | 既定値 | 説明 |
| --- | --- | --- | --- |
| `*text_parts` | `str...` | 必須 | タイトルテキスト。複数の部分に分割できます（別々に色付け可能）。サンプルでは単一の部分で 4 つのバリエーションを示します |
| `include_underline` | `bool` | `True` | 下線を描画するかどうか。`False` の場合、線はまったく表示されません |
| `match_underline_width_to_text` | `bool` | `False` | 下線の幅。`False` の場合は画面幅いっぱい、`True` の場合はテキスト幅に合わせます |
| `underline_buff` | `float` | `MED_SMALL_BUFF` (0.25) | 下線とテキストの間隔。サンプルでは明確に広い間隔として `0.55` を使用します |

#### サンプル：4 つの組み合わせ（デフォルト / テキスト幅の帯 / 下線なし / 広い間隔）

```python
import os
import subprocess
import sys
from real_time_manim import (
    Scene, MathTex, BulletedList, Title, Text, Rectangle, VGroup,
    BLUE, GREEN, RED, ORANGE, YELLOW, PURPLE, TEAL, GOLD, GREY_B, WHITE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    Create, FadeIn, FadeOut, Write, MED_LARGE_BUFF, SMALL_BUFF,
)
from real_time_manim.vulkan_bind import MLWindow, Wait
from real_time_manim.record import fast_record_scene

class TitleDemo(Scene):
    def construct(self):
        win = MLWindow(1920, 1080)   # RTM ウィンドウを作成
        win.scene = self   # "self" という名前の manim シーンを "win" という名前の RTM ウィンドウにバインド

        # —— デフォルト：画面幅いっぱいの下線付き ——
        t1 = Title("Chapter 1")   # "*text_parts" パラメータ
        win.play(Write(t1), run_time=1.2)   # デフォルトの下線は画面幅いっぱいに広がる
        win.play(FadeOut(t1), run_time=0.8)

        # —— match_underline_width_to_text：下線はテキスト幅のみ ——
        t2 = Title("Chapter 2", match_underline_width_to_text=True)   # "match_underline_width_to_text=True" パラメータ
        win.play(Write(t2), run_time=1.2)
        win.play(FadeOut(t2), run_time=0.8)

        # —— include_underline=False：下線なし ——
        t3 = Title("Chapter 3", include_underline=False)   # "include_underline=False" パラメータ
        win.play(Write(t3), run_time=1.2)
        win.play(FadeOut(t3), run_time=0.8)

        # —— underline_buff：下線とテキストの間隔 ——
        t4 = Title("Chapter 4", match_underline_width_to_text=True,
                   underline_buff=0.55)   # "underline_buff=0.55" パラメータ（デフォルトは MED_SMALL_BUFF）
        win.play(Write(t4), run_time=1.5)   # 下線がテキストから明確に離れて見える
        win.play(Wait(1.6))   # 結果を見るために保持
        win.close()   # RTM ウィンドウを閉じる
```

このコードの動作：4 つのタイトルが順番に表示され、フェードアウトします。

- 最初のものは何も渡さないため、下線は画面幅いっぱいになります。
- 2 番目のものは `match_underline_width_to_text=True` を使用するため、下線はテキスト幅に一致します。
- 3 番目のものは `include_underline=False` を使用するため、下線はありません。
- 4 番目のものは `underline_buff` を 0.55 に上げ、テキストからの間隔を明確に広げています。

<video src="../../en_US/04-Shapes-and-Text/assets/RTM output/09b-Substrings-and-Lists-title.mp4" controls width="560"></video>

> 注意: デフォルトでは `Title` は画面の**上端**にぴったり付き、全幅に広がるため、ページヘッダーとして機能します。複数のテキスト部分（`Title("A", "B")`）は 1 行に結合され、別々に色付けできます。

---

関連: [LaTeX](09-LaTeX.md) · [テキスト](08-テキスト.md) · [Brace アノテーション](16-Brace-アノテーション.md)
